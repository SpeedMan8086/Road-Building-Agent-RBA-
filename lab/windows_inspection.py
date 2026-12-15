"""Manual STAB-06 inspection and synthetic recovery candidate. No CLI or dispatcher."""
from copy import deepcopy
from dataclasses import asdict
import re
import subprocess

from bridge.contracts import FixtureID, InspectionRequest, Limits, bounded_json, request_dict
from bridge.host import verify_scripts
from bridge.validation import qualify_expected, validate_result
from lab import windows_native as native, windows_profile as win
from lab.contracts import LabError, open_input, reject_links
from mutation import host
from mutation.contracts import LIMITS, parse_request, revision
from mutation.storage import check_storage, copy, write
from mutation.validation import qualify_source, validate

ROAD = "cdc148357e9d05640a954559e85585d430e9a5877bffb7547903552bd09d079c"
RECEIPT = "55e5373c59be21ec1c9eac145ade2ab8130f1057052495ab30304ce4f1143865"
LIMIT_ERROR = "Scene exceeds bounded object/geometry/UV limits; no complete result"
PROTECTED = ["protected_stored_semantics"]
SCRIPTS = {
    "read": "bridge/blender/inspect_scene.py",
    "limit": "bridge/blender/inspect_scene.py",
    "create_guard": "mutation/blender/create_guard.py",
    "source": "mutation/blender/inspect.py",
    "corrupt": "mutation/blender/corrupt.py",
    "candidate": "mutation/blender/inspect.py",
    "recovery": "mutation/blender/inspect.py",
}


def original(root):
    parent = reject_links(root / "engineering_artifacts/native/probe-staging")
    entries = list(parent.iterdir())
    if len(entries) != 1:
        raise LabError("Missing or ambiguous ENG-002 stage")
    stage = reject_links(entries[0])
    with open_input(stage / "VERIFIED", 0):
        pass
    source = stage / "nominal/road001.blend"
    if ((stage / "QUARANTINED").exists() or host.digest(stage / "native.json") != RECEIPT
            or host.digest(source) != ROAD or source.stat().st_size != 94456):
        raise LabError("Unexpected ENG-002 evidence")
    return source


def pins():
    table = {**host.verify_code(), **verify_scripts()}
    names = set(SCRIPTS.values()) | {
        "bridge/geometry.py", "bridge/contracts.py", "mutation/__init__.py",
        "mutation/blender/common.py", "mutation/blender/snapshot.py", "mutation/contracts.py",
        "mutation/validation.py", "mutation/fixtures/span_expected.json",
    }
    return {"bridge/__init__.py": "3b859d3b5d5357d014ed894f9004d3e5dd12aac4068712ff3062c49ddee62479",
            **{name: table[name] for name in sorted(names)}}


def freeze(base, custody):
    extra = pins()
    fixed = base / "fixed"
    for name, sha in extra.items():
        folder = fixed
        for part in name.split("/")[:-1]:
            folder /= part
            if folder not in custody.folders:
                folder.mkdir()
                custody.directory(folder)
        src = native.HERE.parent / name
        size = src.stat().st_size
        win.copy_verified(src, fixed / name, size, sha)
        custody.file(fixed / name, size, sha)
    return {**extra, **{"lab/" + name: sha for name, sha in native.INPUTS.items()}}


def transcript(step, script, work, code, output):
    """Match only the two predicted exception traces. Unexpected output stops the group."""
    if (step not in SCRIPTS or type(code) is not int or type(output) is not str
            or len(output.encode()) > 65536 or code != (17 if step in ("limit", "candidate") else 0)):
        raise LabError("Unexpected child outcome")
    time, _, actual = output.partition(" ")
    if not re.fullmatch(r"00:[0-5][0-9]\.[0-9]{3}", time):
        raise LabError("Missing read time")
    expected = f' blend            | Read blend: "{work / "input.blend"}"\n'
    if step in ("create_guard", "corrupt"):
        expected += 'Info: Saved as "candidate.blend"\r\n'
    if code == 17:
        frames = ["Traceback (most recent call last):"]
        if step == "limit":
            frames.extend([f'  File "{script}", line 121, in <module>',
                           "    result = inspect(root)",
                           f'  File "{script}", line 39, in inspect',
                           f'    raise LabError("{LIMIT_ERROR}")',
                           f"lab.contracts.LabError: {LIMIT_ERROR}"])
        else:
            frames.extend([f'  File "{script}", line 22, in <module>',
                           "    if result['status']!='passed': raise LabError('Independent rejection: '+str(result['errors']))",
                           "    " + " "*31 + "^"*63,
                           f"lab.contracts.LabError: Independent rejection: {PROTECTED}"])
        expected += "\r\n".join(frames) + f"\r\n\nError: script failed, file: '{script}', exiting.\n"
    expected += "Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)\n\nBlender quit\n"
    if actual != expected:
        raise LabError("Unexpected Blender diagnostic")


def check_guard_materials(snapshot):
    materials = snapshot["materials"]
    if (len(materials) != 2 or materials[0]["name"] != "Material"
            or materials[0]["properties"]["use_fake_user"] is not True
            or materials[1]["name"] != "Protected_Material"
            or materials[1]["properties"]["use_fake_user"] is not False):
        raise LabError("Guard material retention mismatch")


def check_fault(baseline, snapshot):
    """Predict the fixed fault on a copy of the qualified source, never repair the candidate."""
    expected = deepcopy(baseline)
    try:
        guard, = (o for o in expected["objects"] if o["name"] == "Protected_Sentinel")
        actual, = (o for o in snapshot["objects"] if o["name"] == "Protected_Sentinel")
        obj = guard["properties"]
        mesh = guard["mesh"]
        props = mesh["properties"]
        if (props["auto_texspace"] is not True or props["use_auto_texspace"] is not True
                or obj["scale"] != [1, 1, 1] or obj["dimensions"] != [2, 2, 0]
                or props["texspace_location"] != [1, 1, 0] or props["texspace_size"] != [1, 1, 1]
                or [v["co"] for v in mesh["vertices"]] != [[0, 0, 0], [2, 0, 0], [2, 2, 0], [0, 2, 0]]):
            raise LabError("Unexpected guard baseline")
        # The only raised corner gives Z bounds [0, 0.25]. Blender replaces the
        # flat axis fallback size of 1 with the nonzero half-extent.
        mesh["vertices"][0]["co"][2] = 0.25
        obj["dimensions"][2] = 0.25
        props["texspace_location"][2] = 0.125
        props["texspace_size"][2] = 0.125
        if revision({k: v for k, v in guard.items() if k != "derived"}) != revision(
                {k: v for k, v in actual.items() if k != "derived"}):
            raise LabError("Incorrect synthetic fault")
    except LabError:
        raise
    except (KeyError, TypeError, IndexError, ValueError) as exc:
        raise LabError("Unexpected sentinel challenge") from exc
    if validate(expected, snapshot, changed=True)["status"] != "passed":
        raise LabError("Unexpected collateral change")


class _Trial:
    Store = host.Store
    inputs = staticmethod(host.inputs)
    verify_code = staticmethod(host.verify_code)

    def __init__(self, base, custody, fixed):
        self.base, self.custody, self.fixed = base, custody, fixed
        self.records = {}
        self.next = "read"

    def _run(self, step, root, job, source, baseline=None):
        if self.next != step or step not in SCRIPTS:
            raise LabError("Unapproved launch order")
        self.next = None  # Fail closed even if the transaction host attempts recovery.
        if native.inventory(self.base / "fixed") != self.fixed:
            raise LabError("Changed fixed tree")
        root = reject_links(root)
        root.mkdir()
        self.custody.directory(root)
        write(root / "job.json", job)
        if baseline is not None:
            write(root / "baseline.json", baseline)
        copy(source, root / "input.blend", job["input_sha256"])
        before = native.inventory(root)
        for name, sha in before.items():
            self.custody.file(root / name, (root / name).stat().st_size, sha)
        home = self.base / ("home-" + step)
        home.mkdir()
        runtime = self.base / "runtime"
        env = native.environment(home, runtime)
        script = self.base / "fixed" / SCRIPTS[step]
        command = [str(runtime / "blender.exe"), "--background", "--factory-startup",
                   "--disable-autoexec", "--offline-mode", "--threads", "1",
                   "--python-exit-code", "17", "--python", str(script), "--", str(root)]
        log = root / "combined.log"
        with subprocess.Popen(command, cwd=home, env=env, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              creationflags=subprocess.CREATE_NO_WINDOW) as child:
            rc = win.capture(child, log, 60)
        with open_input(log, 65536) as stream:
            transcript(step, script, root, rc, stream.read(65537).decode("utf-8"))
        if native.inventory(self.base / "fixed") != self.fixed:
            raise LabError("Changed fixed tree after child")
        if child.pid in [r["pid"] for r in self.records.values()]:
            raise LabError("Reused process identity")
        outputs = {"snapshot.json", "validation.json"}
        if step in ("read", "limit"):
            outputs = {"inspection.json"}
        elif step in ("create_guard", "corrupt"):
            outputs = {"candidate.blend"}
        expected = set(before) | outputs | {"combined.log"}
        after = native.inventory(root)
        if ({p.name for p in root.iterdir()} != expected or not before.items() <= after.items()
                or host.digest(source) != job["input_sha256"]):
            raise LabError("Stage inventory changed")
        for name in outputs | {"combined.log"}:
            self.custody.file(root / name, (root / name).stat().st_size, after[name])
        check_storage(root)
        check_storage(home)
        record = dict(pid=child.pid, returncode=rc, failure=None, artifacts=after)
        write(root / "process.json", record)
        self.records[step] = record
        return record

    def road(self, source):
        request = InspectionRequest(FixtureID.ROAD)
        for step, cap in (("read", 4096), ("limit", 21)):
            root = self.base / step
            limits = Limits(vertices=cap).validate()
            job = dict(request=request_dict(request), limits=asdict(limits), input_sha256=ROAD)
            proc = self._run(step, root, job, source)
            report = bounded_json(root / "inspection.json", limits.report_bytes)
            if step == "read":
                validate_result(report, request, ROAD, limits)
                qualify_expected(report, bounded_json(self.base / "fixed/lab/fixtures/road001.json", 65536), None)
                if proc["pid"] != report["pid"]:
                    raise LabError("Inspection identity mismatch")
                self.next = "limit"
            elif revision(report) != revision(dict(schema_version=1, status="failed", errors=[LIMIT_ERROR])):
                raise LabError("Unexpected negative inspection")
        self.next = "create_guard"

    def stage(self, root, kind, job, source, timeout):
        if kind != "corrupt" or timeout != 60:
            raise LabError("Unexpected worker")
        proc = self._run(kind, root, job, source)
        self.next = "candidate"
        return proc

    def inspect(self, root, source, fixture, mode="source", baseline=None):
        if fixture != "guard001" or mode not in ("source", "candidate", "recovery"):
            raise LabError("Unexpected inspection")
        job = dict(input_sha256=host.digest(source), fixture_id=fixture, mode=mode)
        if baseline is not None:
            job["baseline_revision"] = revision(baseline)
        proc = self._run(mode, root, job, source, baseline)
        snapshot = bounded_json(root / "snapshot.json", LIMITS["report_bytes"])
        check_guard_materials(snapshot)
        result = bounded_json(root / "validation.json", LIMITS["report_bytes"])
        expected = (qualify_source(snapshot, True) if mode == "source"
                    else validate(baseline, snapshot, changed=mode == "candidate"))
        if (revision(result) != revision(dict(expected, pid=proc["pid"], input_sha256=job["input_sha256"]))
                or result["errors"] != (PROTECTED if mode == "candidate" else [])):
            raise LabError("Contradictory measurements")
        if mode == "candidate":
            check_fault(baseline, snapshot)
            self.next = "recovery"
        return result, snapshot

    def recovery(self, source):
        root = self.base / "tx"
        root.mkdir()
        (root / "sources").mkdir()
        (root / "transactions").mkdir()
        self._run("create_guard", root / "guard", {"input_sha256": ROAD}, source)
        guard = root / "guard/candidate.blend"
        sha = host.digest(guard)
        fixed = root / "sources/guard001.blend"
        copy(guard, fixed, sha)
        self.next = "source"
        _, before = self.inspect(root / "baseline", fixed, "guard001")
        snap = root / "sources/guard001.json"
        write(snap, before)
        store = self.Store.create(root / "authority")
        store.register("guard001", dict(sha256=sha, revision=revision(before), snapshot_sha256=host.digest(snap)))
        request = parse_request(store.issue("guard001", "SYNTHETIC_ENGINEER_ENG004"))
        self.next = "corrupt"
        tx = host._execute(root, request, engineering_fault="corrupt", _adapter=self)
        check_storage(root)
        evidence = tx["evidence"]
        if (list(self.records) != list(SCRIPTS) or tx["state"] != "recovery_verified"
                or evidence["failure"] != f"Independent validator rejected: {PROTECTED}"
                or sha != evidence["recovered_sha256"] or revision(before) != evidence["recovered_revision"]
                or evidence["candidate_sha256"] != evidence["quarantined_candidate_sha256"]
                or sha == evidence["candidate_sha256"] or store.unfinished()):
            raise LabError("Recovery not demonstrated")
        return tx


def reviewed_inspection():
    """Manual only after independent approval of the exact revision and runtime."""
    root = native.HERE.parents[1]
    source = original(root)
    pins()
    with native._stage("inspection") as (base, custody, probe):
        custody.file(source, 94456, ROAD)
        trial = _Trial(base, custody, freeze(base, custody))
        trial.road(source)
        tx = trial.recovery(source)
        if original(root) != source or native.inventory(base / "fixed") != trial.fixed:
            raise LabError("Changed inputs")
        total = 0
        for folder in ["read", "limit", "tx"] + ["home-" + key for key in SCRIPTS]:
            for name in native.inventory(base / folder):
                total += (base / folder / name).stat().st_size
                if total > 256 * 1024**2:
                    raise LabError("Aggregate case limit")
        write(base / "inspection.json", dict(probe=probe, stages=trial.records, transaction=tx))
    return base
