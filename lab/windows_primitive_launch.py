"""Manual ENG-005 positive trial only. Separate PM authorization is required.

No CLI, caller-supplied path, fault, plan, retry or promotion. The previous
recovery receipt and stage capacity are independent preconditions.
"""
import subprocess
import sqlite3
from contextlib import closing

from bridge.contracts import LabError, bounded_json
from bridge.host import verify_scripts
from construction import host
from construction.contracts import ConstructionRequest, parse_request
from lab import windows_native as native, windows_primitives as oracle, windows_profile as win
from lab.contracts import open_input, reject_links
from mutation import host as engine
from mutation.contracts import LIMITS, revision
from mutation.storage import check_storage, copy, write

SCRIPTS = dict(create="source", source="inspect", mutate="mutate", candidate="inspect")
EVENTS = ["fixture_registered", "approval_issued", "authorized_consumed",
          "checkpoint_verified", "executing", "candidate_saved",
          "independently_validated", "awaiting_review"]
FIXTURE = "construction001"
FIXED_SHA = "39659cc208a99e911288537199db9adfa509a6eb755225c43165985a9b76e728"


def pins():
    table = {**host.verify_code(), **verify_scripts(),
             "bridge/__init__.py":"3b859d3b5d5357d014ed894f9004d3e5dd12aac4068712ff3062c49ddee62479",
             "lab/__init__.py":native.INPUTS["__init__.py"]}
    names = {"bridge/__init__.py","bridge/contracts.py","bridge/geometry.py",
             "construction/__init__.py","construction/contracts.py","construction/fixtures/oracle.py",
             "construction/fixtures/specification.json","construction/geometry.py",
             "construction/plans.py","construction/validation.py","lab/__init__.py","lab/contracts.py",
             "mutation/__init__.py","mutation/blender/common.py","mutation/blender/snapshot.py",
             "mutation/contracts.py"}
    names.update("construction/blender/"+n+".py" for n in ("source","inspect","mutate","operations","sentinel"))
    files = {n:table[n] for n in sorted(names)}
    if revision(files) != FIXED_SHA:
        raise LabError("Primitive inputs changed")
    return files


def freeze(base, custody):
    fixed = base / "fixed"
    files = pins()
    for name, sha in files.items():
        if name.startswith("lab/"):
            continue  # Already held by the native runtime supervisor.
        src = native.HERE.parent / name
        folder = fixed
        for part in name.split("/")[:-1]:
            folder /= part
            if folder not in custody.folders:
                folder.mkdir()
                custody.directory(folder)
        size = src.stat().st_size
        win.copy_verified(src, fixed / name, size, sha)
        custody.file(fixed / name, size, sha)
    if native.inventory(fixed) != files:
        raise LabError("Primitive tree mismatch")
    return files


def _child(base, step, folder):
    home = base / ("home-" + step)
    home.mkdir()
    runtime = base / "runtime"
    env = native.environment(home, runtime)
    script = base / "fixed/construction/blender" / (SCRIPTS[step] + ".py")
    command = [str(runtime / "blender.exe"), "--background", "--factory-startup",
               "--disable-autoexec", "--offline-mode", "--threads", "1",
               "--python-exit-code", "17", "--python", str(script), "--", str(folder)]
    log = folder / "combined.log"
    with subprocess.Popen(command, cwd=home, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          creationflags=subprocess.CREATE_NO_WINDOW) as child:
        rc = win.capture(child, log, 60)
    return child.pid, rc


class _Trial:
    REQUEST_TYPE = ConstructionRequest
    Store = host.Store
    verify_code = staticmethod(host.verify_code)
    inputs = staticmethod(host.inputs)

    def __init__(self, base, custody, fixed):
        self.base, self.custody, self.fixed = base, custody, fixed
        self.records = {}
        self.next = "create"

    def _budget(self):
        total = check_storage(self.base / "tx")
        for step in self.records:
            total += check_storage(self.base / ("home-" + step))
        if total > 256 * 1024**2:
            raise LabError("Aggregate primitive limit")

    def _run(self, step, folder, job, source=None, baseline=None):
        if (step != self.next or step not in SCRIPTS or step in self.records
                or native.inventory(self.base / "fixed") != self.fixed):
            raise LabError("Unapproved primitive stage")
        self.next = None
        folder = reject_links(folder)
        folder.relative_to(self.base / "tx")
        folder.mkdir()
        self.custody.directory(folder)
        write(folder / "job.json", job)
        if source is not None:
            copy(source, folder / "input.blend", job["input_sha256"])
        if baseline is not None:
            write(folder / "baseline.json", baseline)
        before = native.inventory(folder)
        for name, sha in before.items():
            self.custody.file(folder / name, (folder / name).stat().st_size, sha)
        pid, rc = _child(self.base, step, folder)
        with open_input(folder / "combined.log", 65536) as log:
            oracle.transcript(step, folder, rc, log.read(65537))
        if (type(pid) is not int or pid <= 0 or any(r["pid"] == pid for r in self.records.values())
                or native.inventory(self.base / "fixed") != self.fixed):
            raise LabError("Primitive process or script identity")
        outputs = {"candidate.blend"} if step in ("create","mutate") else {"snapshot.json","validation.json"}
        expected = set(before) | outputs | {"combined.log"}
        after = native.inventory(folder)
        if (set(after) != expected or {p.name for p in folder.iterdir()} != expected
                or not before.items() <= after.items()
                or source is not None and engine.digest(source) != job["input_sha256"]):
            raise LabError("Primitive artifact integrity")
        for name in outputs | {"combined.log"}:
            path = folder / name
            if not path.stat().st_size:
                raise LabError("Empty primitive artifact")
            self.custody.file(path, path.stat().st_size, after[name])
        rec = dict(pid=pid,returncode=rc,failure=None,artifacts=after)
        self.records[step] = rec
        write(folder / "process.json", rec)
        process = folder / "process.json"
        self.custody.file(process,process.stat().st_size,engine.digest(process))
        self._budget()
        return rec

    def stage(self, root, kind, job, source, timeout):
        if (kind != "mutate" or timeout != 60 or job != dict(
                input_sha256=self.request.source_sha256,request=self.request.data())):
            raise LabError("Unexpected primitive request")
        rec = self._run("mutate", root, job, source)
        self.next = "candidate"
        return rec

    def inspect(self, root, source, fixture, mode="source", baseline=None, *, request=None):
        if fixture != FIXTURE or mode not in ("source","candidate"):
            raise LabError("Unapproved primitive inspection")
        sha = engine.digest(source)
        job = dict(mode=mode, fixture_id=fixture, input_sha256=sha)
        if mode == "candidate":
            if request != self.request or revision(baseline) != request.geometry_revision:
                raise LabError("Primitive baseline mismatch")
            job.update(request=request.data(),baseline_revision=revision(baseline))
        rec = self._run(mode, root, job, source, baseline)
        snapshot = bounded_json(root / "snapshot.json", LIMITS["report_bytes"])
        result = bounded_json(root / "validation.json", LIMITS["report_bytes"])
        if mode == "source":
            oracle.source(snapshot,result,rec["pid"],sha)
        else:
            ids = {step:r["pid"] for step,r in self.records.items()}
            oracle.candidate(baseline,snapshot,request,result,ids,request.source_sha256,sha)
        return result, snapshot

    def run(self):
        root = self.base / "tx"
        for folder in (root, root / "sources", root / "transactions"):
            folder.mkdir()
            self.custody.directory(folder)
        self._run("create",root / "create",{})
        source = root / "sources/construction001.blend"
        created = root / "create/candidate.blend"
        sha = engine.digest(created)
        copy(created,source,sha)
        self.custody.file(source,source.stat().st_size,sha)
        self.next = "source"
        _, before = self.inspect(root / "baseline",source,FIXTURE)
        snap = root / "sources/construction001.json"
        write(snap,before)
        self.custody.file(snap,snap.stat().st_size,engine.digest(snap))
        store = self.Store.create(root / "authority")
        store.register(FIXTURE,dict(sha256=sha,revision=revision(before),snapshot_sha256=engine.digest(snap)))
        self.request = parse_request(store.issue("primitives","SYNTHETIC_ENGINEER_ENG005"))
        self.next = "mutate"
        tx = engine._execute(root,self.request,_adapter=self)
        self._verify(store,tx)
        self._budget()
        return tx

    def _verify(self, store, tx):
        if (tx["state"] != "awaiting_review" or tuple(self.records) != oracle.STEPS
                or store.unfinished() or tx["request"] != self.request.data()):
            raise LabError("Incomplete primitive trial")
        with store.transaction() as db:
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise LabError("Primitive journal integrity")
            approval = store.check(db, self.request.data(), tx["id"])
            history = [store.decode(p) for p, in db.execute("SELECT payload FROM events ORDER BY seq")]
            if (approval != tx["approval"] or store.get(db,"transaction",tx["id"]) != tx
                    or [e["event"] for e in history] != EVENTS
                    or any(e["transaction"] != tx["id"] for e in history[2:])):
                raise LabError("Primitive journal sequence")
        evidence = tx["evidence"]
        src = self.records["create"]["artifacts"]["candidate.blend"]
        dst = self.records["mutate"]["artifacts"]["candidate.blend"]
        if (src != self.request.source_sha256 or src != evidence["checkpoint_sha256"]
                or dst != evidence["candidate_sha256"] or src == dst
                or evidence["worker_pid"] != self.records["mutate"]["pid"]
                or evidence["validation"]["pid"] != self.records["candidate"]["pid"]
                or evidence["validation"]["input_sha256"] != dst):
            raise LabError("Primitive receipt mismatch")


def _recovery(root):
    # Additional evidence interlock only. PM still checks exact head and provenance.
    area = reject_links(root / "engineering_artifacts/inspection/probe-staging")
    entries = list(area.iterdir())
    if len(entries) >= 3:
        raise LabError("Retained stage limit reached")
    verified = [reject_links(p) for p in entries if (reject_links(p) / "VERIFIED").exists()]
    if len(verified) != 1:
        raise LabError("Unique verified recovery required")
    stage, = verified
    with open_input(stage / "VERIFIED", 0):
        pass
    if (stage / "QUARANTINED").exists():
        raise LabError("Ambiguous recovery")
    path = stage / "inspection.json"
    digest = engine.digest(path)
    receipt = bounded_json(path,LIMITS["report_bytes"])
    tx = receipt["transaction"]
    ev = tx["evidence"]
    report = ev["recovery_validation"]
    steps = receipt["stages"]
    names = {"read","limit","create_guard","source","corrupt","candidate","recovery"}
    if (set(steps) != names or len({s["pid"] for s in steps.values()}) != 7
            or any(type(s["pid"]) is not int or s["pid"] <= 0 for s in steps.values())
            or any(s["returncode"] != (17 if n in ("limit","candidate") else 0)
                   or s["failure"] is not None for n,s in steps.items())
            or tx["state"] != "recovery_verified" or tx["request"]["fixture_id"] != "guard001"
            or tx["approval"]["state"] != "consumed" or tx["approval"]["transaction"] != tx["id"]
            or ev["failure"] != "Independent validator rejected: ['protected_stored_semantics']"
            or ev["candidate_sha256"] != ev["quarantined_candidate_sha256"]
            or ev["candidate_sha256"] == ev["source_sha256"]
            or not (ev["checkpoint_sha256"] == ev["recovered_sha256"] == ev["source_sha256"]
                    == report["input_sha256"] == tx["request"]["source_sha256"])
            or not (ev["recovered_revision"] == report["after_revision"] == report["before_revision"]
                    == tx["request"]["geometry_revision"])
            or report["status"] != "passed" or report["errors"] or report["pid"] != steps["recovery"]["pid"]):
        raise LabError("Invalid prior recovery")
    auth = stage / "tx/authority"
    prior = engine.Store(auth)
    journal = auth / "journal.sqlite"
    if any((auth / ("journal.sqlite"+s)).exists() for s in ("-journal","-wal","-shm")):
        raise LabError("Unsettled recovery database")
    with closing(sqlite3.connect(journal.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        prior.verify(db)
        if (db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                or prior.get(db,"transaction",tx["id"]) != tx
                or prior.get(db,"approval",tx["request"]["approval_id"]) != tx["approval"]
                or engine.digest(path) != digest):
            raise LabError("Unverified recovery receipt")
    return path, digest


def reviewed_primitives():
    """Manual only after independent #27 recovery acceptance, custody and exact PM grant."""
    pins()
    prior, digest = _recovery(native.HERE.parents[1])
    with native._stage("primitive") as (base, custody, probe):
        custody.file(prior,prior.stat().st_size,digest)
        trial = _Trial(base,custody,freeze(base,custody))
        tx = trial.run()
        if pins() != native.inventory(base / "fixed"):
            raise LabError("Changed primitive inputs")
        write(base / "primitives.json",dict(probe=probe,stages=trial.records,transaction=tx,
                                          prior_receipt_sha256=digest,fixed_sha256=FIXED_SHA))
    return base
