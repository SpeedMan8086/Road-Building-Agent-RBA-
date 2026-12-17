"""Review-only example with synthetic bindings. Dedicated five-process synthetic touge001 qualification. No CLI or promotion.

Requires separate reviewed, one-shot external admission including archive proof.
Uses the same staged containment and transaction sequence as ENG-005.
"""
from contextlib import contextmanager
import ctypes
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import subprocess

from bridge.contracts import LabError, bounded_json
from construction import host
from construction.contracts import ConstructionRequest, parse_request
from lab import windows_native as native, windows_primitives as oracle, windows_profile as win
from lab import windows_touge as gate, windows_runtime_census as census
from lab.windows_primitive_launch import _recovery, pins as primitive_inputs
from lab.contracts import open_input, reject_links, digest
from mutation import host as engine
from mutation.contracts import LIMITS, revision
from mutation.storage import check_storage, copy, write

SCRIPTS = dict(create="construction/blender/source.py", source="construction/blender/inspect.py",
               mutate="lab/windows_touge_worker.py", candidate="construction/blender/inspect.py")
EVENTS = ["fixture_registered", "approval_issued", "authorized_consumed",
          "checkpoint_verified", "executing", "candidate_saved",
          "independently_validated", "awaiting_review"]
FIXTURE = "construction001"

FIXED_SHA = "c7e3c7683e43ccea97e8c315604f0205af6a88743a6fe4a26b1ee13269a74f75"
PRIOR = "7c6742935ba0c60e290c12eb5b5874c26f618308b5c8130035fef9d43f4cadfe"
MIB = 1024**2
MAX_STAGE = 1280 * MIB
RETAINED = 1769415747


def pins():
    files = primitive_inputs()
    del files["construction/blender/mutate.py"]
    for name in ("windows_primitives.py", "windows_touge.py", "windows_touge_worker.py"):
        files["lab/" + name] = digest(native.HERE / name)
    if len(files) != 23 or revision(files) != FIXED_SHA:
        raise LabError("Unreviewed touge inputs")
    return files


def capacity(count, retained, total, shared, tx, available):
    if (any(type(x) is not int or x < 0 for x in (count, retained, total, shared, tx, available))
            or count != 2 or retained != RETAINED or available < MAX_STAGE
            or total > MAX_STAGE or shared > 256*MIB or tx > 96*MIB
            or total + retained > 3111593027):
        raise LabError("Touge capacity")


def size(root):
    total = 0
    import stat
    stack = [reject_links(root)]
    while stack:
        with os.scandir(stack.pop()) as entries:
            for item in entries:
                st = os.lstat(item.path)
                if getattr(st, "st_file_attributes", 0) & 0x400:
                    raise LabError("Reparse stage entry")
                if stat.S_ISDIR(st.st_mode):
                    stack.append(item.path)
                elif stat.S_ISREG(st.st_mode) and st.st_nlink == 1:
                    total += st.st_size
                else:
                    raise LabError("Unbound stage entry")
    return total


def admission(root):
    prior, sha = _recovery(root)
    area = prior.parent.parent
    pair = list(area.iterdir())
    other = [p for p in pair if p != prior.parent]
    if sha != PRIOR or len(other) != 1 or not reject_links(other[0]).is_dir():
        raise LabError("Wrong retained pair")
    with open_input(other[0] / "QUARANTINED", 0):
        pass
    if digest(other[0] / "tx/authority/journal.sqlite") != "e6fbd6a5678a5ee17c6a1d705f9312f5ec16d8e3ce5f76ceb6387b60f3ecd80e":
        raise LabError("Wrong blocked journal")
    capacity(len(pair), size(area), 0, 0, 0, shutil.disk_usage(root).free)
    return prior


def pair_check(pool, pair, stage):
    if (len(pair) != 2 or stage in pair or set(pool.iterdir()) != pair | {stage}
            or sum(size(p) for p in pair) != RETAINED):
        raise LabError("Retained stage drift")


def guard(root, prior, custody, post_sha):
    # Caller independently authenticates the exact post receipt before entry.
    from mutation.contracts import sha
    private = root / "synthetic"
    folder = private / "fixture-receipts"
    post = folder / "after.json"
    for q in (root, private, folder):
        custody.directory(q)
    custody.file(post, post.stat().st_size, sha(post_sha))
    custody.file(folder / "before.json", (folder / "before.json").stat().st_size,
                 "716e23d6d84a4338d816eb1f4708fced83108f3de057442ec30239d2ddf5bea2")
    receipt = private / "fixture-proof.json"
    custody.file(receipt,receipt.stat().st_size,
                 "7435819efc773f389c6546c00000dcf8b9059e3a3636b059f7e998331f315cd3")
    archive = private / "fixture-archive"
    custody.directory(archive)
    project = bounded_json(receipt, LIMITS["report_bytes"])["payload"]["project_relative"]
    candidate = archive / project
    candidate.relative_to(archive)
    for directory in reversed(candidate.relative_to(archive).parents):
        custody.directory(archive / directory)
    custody.file(candidate, candidate.stat().st_size,
                 "c2f5860c8b8c677bd5aaa7f034a8c350867640b01ebb502665c42c6f9254ddb5")
    custody.file(archive / "VERIFIED", 0, hashlib.sha256(b"").hexdigest())
    pool = prior.parent.parent
    pair = set(pool.iterdir())
    if len(pair) != 2 or prior.parent not in pair:
        raise LabError("Lost retained pair")
    custody.directory(pool)
    for path in pair:
        verified = path == prior.parent
        for folder in (path, path / "tx", path / "tx/authority"):
            custody.directory(folder)
        mark = path / ("VERIFIED" if verified else "QUARANTINED")
        custody.file(mark,0,hashlib.sha256(b"").hexdigest())
        journal = path / "tx/authority/journal.sqlite"
        custody.file(journal,journal.stat().st_size,
                     "27f53c2a3167410ffb28342c778697d610ce096c5c999b5b3817ce4951334913"
                     if verified else "e6fbd6a5678a5ee17c6a1d705f9312f5ec16d8e3ce5f76ceb6387b60f3ecd80e")
    return pair


def result(step, folder, pid, code, raw, probe_pid, records):
    oracle.transcript(step, folder, code, raw)
    if (type(pid) is not int or pid <= 0 or pid == probe_pid
            or any(r["pid"] == pid for r in records.values())):
        raise LabError("Touge process identity")


def freeze(base, custody):
    fixed = base / "fixed"
    files = pins()
    for name, sha in files.items():
        if name in ("lab/__init__.py", "lab/contracts.py"):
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
        raise LabError("Touge tree mismatch")
    return files


def _child(base, step, folder):
    home = base / ("home-" + step)
    home.mkdir()
    runtime = base / "runtime"
    env = native.environment(home, runtime)
    script = base / "fixed" / SCRIPTS[step]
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
    @staticmethod
    def inputs(root, fixture):
        data = host.inputs(root, fixture)
        # _execute records failed before calling _recover. Block before its copy.
        if any(t["state"] == "failed" for t in data[0].unfinished()):
            raise LabError("Touge stopped, separate recovery authority required")
        return data

    def __init__(self, base, custody, fixed, probe_pid):
        self.probe_pid = probe_pid
        self.base, self.custody, self.fixed = base, custody, fixed
        self.records = {}
        self.next = "create"

    def _budget(self):
        tx = total = check_storage(self.base / "tx")
        if (self.base / "home-probe").exists():
            total += check_storage(self.base / "home-probe")
        for step in self.records:
            total += check_storage(self.base / ("home-" + step))
        capacity(2, RETAINED, size(self.base), total, tx, shutil.disk_usage(self.base).free)

    def _run(self, step, folder, job, source=None, baseline=None):
        if (step != self.next or step not in SCRIPTS or step in self.records
                or native.inventory(self.base / "fixed") != self.fixed):
            raise LabError("Unapproved touge stage")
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
        self._budget()
        pid, rc = _child(self.base, step, folder)
        with open_input(folder / "combined.log", 65536) as log:
            result(step, folder, pid, rc, log.read(65537), self.probe_pid, self.records)
        if native.inventory(self.base / "fixed") != self.fixed:
            raise LabError("Touge process or script identity")
        outputs = {"candidate.blend"} if step in ("create","mutate") else {"snapshot.json","validation.json"}
        expected = set(before) | outputs | {"combined.log"}
        after = native.inventory(folder)
        if (set(after) != expected or {p.name for p in folder.iterdir()} != expected
                or not before.items() <= after.items()
                or source is not None and engine.digest(source) != job["input_sha256"]):
            raise LabError("Touge artifact integrity")
        for name in outputs | {"combined.log"}:
            path = folder / name
            if not path.stat().st_size:
                raise LabError("Empty touge artifact")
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
            raise LabError("Unexpected touge request")
        ident = root.parent.name
        tx = self.base / "tx"
        if (root != tx / "transactions" / ident / "worker"
                or source != root.parent / "checkpoint.blend"):
            raise LabError("Unexpected checkpoint path")
        self.custody.directory(root.parent)
        self.custody.file(source,source.stat().st_size,self.request.source_sha256)
        gate.match_checkpoint(self.Store(tx / "authority"), ident, job, engine.digest(source))
        rec = self._run("mutate", root, job, source)
        self.next = "candidate"
        return rec

    def inspect(self, root, source, fixture, mode="source", baseline=None, *, request=None):
        if fixture != FIXTURE or mode not in ("source","candidate"):
            raise LabError("Unapproved touge inspection")
        sha = engine.digest(source)
        job = dict(mode=mode, fixture_id=fixture, input_sha256=sha)
        if mode == "candidate":
            if request != self.request or revision(baseline) != request.geometry_revision:
                raise LabError("Touge baseline mismatch")
            job.update(request=request.data(),baseline_revision=revision(baseline))
        rec = self._run(mode, root, job, source, baseline)
        snapshot = bounded_json(root / "snapshot.json", LIMITS["report_bytes"])
        result = bounded_json(root / "validation.json", LIMITS["report_bytes"])
        if mode == "source":
            gate.source(snapshot,result,rec["pid"],sha)
        else:
            ids = {step:r["pid"] for step,r in self.records.items()}
            gate.candidate(baseline,snapshot,request,result,ids,request.source_sha256,sha)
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
        self.request = parse_request(store.issue("touge001","SYNTHETIC_ENGINEER_ENG005"))
        self.next = "mutate"
        tx = engine._execute(root,self.request,_adapter=self)
        self._verify(store,tx)
        self._budget()
        return tx

    def _verify(self, store, tx):
        if (tx["state"] != "awaiting_review" or tuple(self.records) != oracle.STEPS
                or store.unfinished() or tx["request"] != self.request.data()):
            raise LabError("Incomplete touge trial")
        with store.transaction() as db:
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise LabError("Touge journal integrity")
            approval = store.check(db, self.request.data(), tx["id"])
            history = [store.decode(p) for p, in db.execute("SELECT payload FROM events ORDER BY seq")]
            if (approval != tx["approval"] or store.get(db,"transaction",tx["id"]) != tx
                    or [e["event"] for e in history] != EVENTS
                    or any(e["transaction"] != tx["id"] for e in history[2:])):
                raise LabError("Touge journal sequence")
        evidence = tx["evidence"]
        src = self.records["create"]["artifacts"]["candidate.blend"]
        dst = self.records["mutate"]["artifacts"]["candidate.blend"]
        if (src != self.request.source_sha256 or src != evidence["checkpoint_sha256"]
                or dst != evidence["candidate_sha256"] or src == dst
                or evidence["worker_pid"] != self.records["mutate"]["pid"]
                or evidence["validation"]["pid"] != self.records["candidate"]["pid"]
                or evidence["validation"]["input_sha256"] != dst):
            raise LabError("Touge receipt mismatch")


def launch_probe(base, runtime, script):
    work = base / "home-probe"
    work.mkdir()
    env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR", "SYSTEMDRIVE")}
    env.update(PATH=str(runtime) + ";" + env["SYSTEMROOT"] + "\\System32",
               PYTHONNOUSERSITE="1", OMP_NUM_THREADS="1")
    for key in ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "TMPDIR",
                "BLENDER_USER_CONFIG", "BLENDER_USER_SCRIPTS", "BLENDER_USER_DATAFILES",
                "BLENDER_USER_EXTENSIONS"):
        (work / key).mkdir()
        env[key] = str(work / key)
    command = [str(runtime / "blender.exe"), "--background", "--factory-startup",
               "--disable-autoexec", "--offline-mode", "--threads", "1",
               "--python-exit-code", "17", "--python", str(script)]
    with subprocess.Popen(command, cwd=work, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          creationflags=subprocess.CREATE_NO_WINDOW) as child:
        code = win.capture(child, base / "probe.log", 60)
    with (base / "probe.log").open("rb") as log:
        output = log.read(65537).decode("utf-8")
    win.clean_probe(code, output, runtime / "5.3/python/bin/python.exe")
    return dict(win.EXPECTED, pid=child.pid, returncode=code, log_sha256=digest(base / "probe.log"), probe_only=True)


HERE = native.HERE


@contextmanager
def guarded_stage(root, prior, custody, post_sha, area):
    pair = guard(root, prior, custody, post_sha)
    custody.file(prior, prior.stat().st_size, PRIOR)
    with win.staging(area) as base:
        yield base, pair


@contextmanager
def _stage(post_sha):
    checkout = "fixture-checkout"
    profile = "inspection"
    inputs = {name: native.INPUTS[name] for name in ("__init__.py", "contracts.py")}
    root = reject_links(HERE.parents[1])
    if (not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode
            or sys.platform != "win32" or digest(sys.executable) != win.PYTHON
            or root.parts[-2:] != ("EXAMPLE_LAB", "FIXTURE") or HERE != root / checkout / "lab"
            or root.resolve() != root or Path.cwd() != root / checkout):
        raise LabError("Wrong Windows lab")
    if sys.flags.optimize or ctypes.windll.shell32.IsUserAnAdmin():
        raise LabError("Require unoptimized nonadmin entry")
    files = win.runtime_index(root / "synthetic/files.json")
    with open_input(root / "synthetic/sizes.json", 512 * 1024) as stream:
        raw = stream.read(512 * 1024 + 1)
    if hashlib.sha256(raw).hexdigest() != win.SIZES:
        raise LabError("Wrong size manifest")
    sizes = json.loads(raw)
    if win.validate_plan(files, sizes) != win.TOTAL or len(files) != 6514:
        raise LabError("Incomplete runtime")
    prior = admission(root)
    job = win.join_job()
    area = reject_links(root / "engineering_artifacts" / profile)
    area.mkdir(exist_ok=True)
    with (census.source(root / "runtime", files, sizes) as source_record,
          win.Custody() as custody,
          guarded_stage(root, prior, custody, post_sha, area) as (base, pair)):
        pair_check(base.parent, pair, base)
        for folder in (root, area.parent, area, base.parent, base):
            custody.directory(folder)
        runtime = base / "runtime"
        fixed = base / "fixed/lab"
        for folder in (runtime, fixed.parent, fixed):
            folder.mkdir()
            custody.directory(folder)
        for src, dest, pins in ((root / "runtime", runtime, files), (HERE, fixed, inputs)):
            for name, sha in pins.items():
                path = dest / name
                folder = dest
                for part in name.split("/")[:-1]:
                    folder /= part
                    if folder not in custody.folders:
                        folder.mkdir()
                        custody.directory(folder)
                length = sizes[name] if dest == runtime else (src / name).stat().st_size
                win.copy_verified(src / name, path, length, sha)
                custody.file(path, length, sha)
        if {p.relative_to(runtime).as_posix() for p in runtime.rglob("*") if not p.is_dir()} != set(files):
            raise LabError("Unexpected runtime entries")
        script = base / "probe.py"
        win.copy_verified(HERE / "blender/probe.py", script, win.PROBE_BYTES, win.PROBE)
        custody.file(script, win.PROBE_BYTES, win.PROBE)
        staged = freeze(base, custody)
        capacity(2, RETAINED, size(base), 0, 0, shutil.disk_usage(base).free)
        stage_record = census.staged(runtime, files, sizes)
        probe = launch_probe(base, runtime, script)
        probe["source_inventory"] = source_record
        probe["pre_probe_inventory"] = stage_record
        used = check_storage(base / "home-probe")
        capacity(2, RETAINED, size(base), used, 0, shutil.disk_usage(base).free)
        if type(probe["pid"]) is not int or probe["pid"] <= 0:
            raise LabError("Missing probe identity")
        if native.inventory(fixed.parent) != staged:
            raise LabError("Unexpected staged code")
        pair_check(base.parent, pair, base)
        yield base, custody, probe, staged
        pair_check(base.parent, pair, base)
        if native.inventory(fixed.parent) != staged:
            raise LabError("Changed staged code")


def reviewed_touge(post_sha):
    """Review snapshot only. No machine binding or launch grant."""
    raise LabError("Live entry disabled in public review snapshot")
