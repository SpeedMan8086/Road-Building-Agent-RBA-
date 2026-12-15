"""Offline primitive supervisor tests. All Blender process output is simulated."""
from contextlib import nullcontext
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import Mock,patch

from bridge.contracts import bounded_json, LabError
from construction import validation,host
from construction.contracts import parse_request
from lab import windows_primitive_launch as launch, windows_primitives as oracle
from lab.contracts import digest
from mutation.storage import write


def exercise(test, before, after):
    # Real stage IO, script checks, authority, validation and signed journal.
    for fault in (None, "warning", "extra", "reused", "hidden"):
        holds = launch.win.Custody() if sys.platform == "win32" else nullcontext(Mock())
        with test.subTest(launch=fault), tempfile.TemporaryDirectory() as tmp, holds as custody:
            base = Path(tmp).resolve()
            fixed = base / "fixed"
            (fixed / "lab").mkdir(parents=True)
            if sys.platform != "win32":
                custody.folders = set()
                custody.directory.side_effect = custody.folders.add
            for folder in (base,fixed,fixed/"lab"):
                custody.directory(folder)
            for n in ("__init__.py","contracts.py"):
                path = fixed / "lab" / n
                path.write_bytes((host.ROOT / "lab" / n).read_bytes())
                custody.file(path,path.stat().st_size,launch.native.INPUTS[n])
            files = launch.freeze(base,custody)
            test.assertEqual(len(files),21)
            trial = launch._Trial(base,custody,files)
            calls = []
            def simulate(stage,step,folder):
                calls.append(step)
                (stage / ("home-"+step)).mkdir()
                job = bounded_json(folder/"job.json",65536)
                pid = len(calls)+40
                if fault=="reused" and step=="source":
                    pid = 41
                read = f'00:00.150  blend            | Read blend: "{folder / "input.blend"}"\n'
                raw = "" if step=="create" else read
                if step!="create":
                    test.assertEqual(digest(folder/"input.blend"),job["input_sha256"])
                if step in ("create","mutate"):
                    (folder/"candidate.blend").write_bytes(("simulated "+step).encode())
                    raw += oracle.SAVE
                else:
                    snap = before if step=="source" else after
                    if step=="candidate":
                        from copy import deepcopy
                        snap = deepcopy(after)
                        if fault=="hidden":
                            snap["objects"][-1]["properties"]["hide_render"] = True
                        baseline = bounded_json(folder/"baseline.json",2*1024**2)
                        result = validation.validate(baseline,snap,parse_request(job["request"]))
                    else:
                        result = validation.qualify_source(before)
                    write(folder/"snapshot.json",snap)
                    write(folder/"validation.json",dict(result,pid=pid,input_sha256=job["input_sha256"]))
                if step=="source" and fault=="warning":
                    raw += "Warning: Library file, loading empty scene\n"
                if step=="mutate" and fault=="extra":
                    (folder/"unknown").touch()
                (folder/"combined.log").write_bytes((raw+oracle.BANNER).encode())
                return pid,0
            with patch.object(launch,"_child",simulate), (test.assertRaises(LabError) if fault else nullcontext()):
                tx = trial.run()
                test.assertEqual(tx["state"],"awaiting_review")
                test.assertEqual(tx["approval"]["state"],"consumed")
                test.assertFalse(host.Store(base/"tx/authority").unfinished())
            count = {"warning":2,"extra":3,"reused":2}.get(fault,4)
            test.assertEqual(calls,list(oracle.STEPS[:count]))
            if count==2:
                test.assertFalse((base/"tx/authority").exists())
            if fault in ("extra","hidden"):
                store = host.Store(base/"tx/authority")
                approval = store.read("approval",trial.request.approval_id)
                test.assertEqual(store.read("transaction",approval["transaction"])["state"],"blocked")


class PrimitiveLaunch(unittest.TestCase):
    def test_no_recovery_no_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            area = root/"engineering_artifacts/inspection/probe-staging"
            area.mkdir(parents=True)
            with patch.object(launch.native,"HERE",root/"primitive-launch/lab"), patch.object(
                    launch.native,"_stage") as stage:
                for count in range(4):
                    if count:
                        (area/str(count)).mkdir()
                    with self.assertRaises(LabError):
                        launch.reviewed_primitives()
                stage.assert_not_called()

    def test_prior_signed_recovery(self):
        # Disposable journal only. This cannot qualify recovery or attest custody.
        from mutation.contracts import parse_request as mutation_request
        from lab.windows_inspection import SCRIPTS
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            stage = root / "engineering_artifacts/inspection/probe-staging/simulation"
            (stage/"tx").mkdir(parents=True)
            (stage/"VERIFIED").touch()
            store = launch.engine.Store.create(stage/"tx/authority")
            h, rev, dst = "1"*64, "2"*64, "3"*64
            store.register("guard001",dict(sha256=h,revision=rev,snapshot_sha256="4"*64))
            request = mutation_request(store.issue("guard001","SYNTHETIC_ENGINEER_ENG004"))
            ident = store.claim(request)
            store.transition(ident,"checkpoint_verified",source_sha256=h,checkpoint_sha256=h)
            store.transition(ident,"executing")
            store.transition(ident,"candidate_saved",candidate_sha256=dst)
            store.transition(ident,"failed",failure="Independent validator rejected: ['protected_stored_semantics']")
            stages = {s:dict(pid=i,returncode=17 if s in ("candidate","limit") else 0,failure=None)
                      for i,s in enumerate(SCRIPTS,1)}
            report = dict(status="passed",errors=[],pid=stages["recovery"]["pid"],input_sha256=h,
                          before_revision=rev,after_revision=rev)
            tx = store.transition(ident,"recovery_verified",recovered_sha256=h,recovered_revision=rev,
                                  quarantined_candidate_sha256=dst,recovery_validation=report)
            path = stage/"inspection.json"
            write(path,dict(stages=stages,transaction=tx))
            self.assertEqual(launch._recovery(root),(path,digest(path)))
            for key,value in (("recovered_sha256",dst),("recovered_revision",h),("unexpected",True)):
                from copy import deepcopy
                altered = deepcopy(tx)
                altered["evidence"][key] = value
                with patch.object(launch,"bounded_json",return_value=dict(stages=stages,transaction=altered)):
                    with self.assertRaises(LabError):
                        launch._recovery(root)
            (stage/"QUARANTINED").touch()
            with self.assertRaises(LabError):
                launch._recovery(root)

    def test_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            with patch.object(launch.subprocess,"CREATE_NO_WINDOW",0,create=True), patch.object(
                    launch.subprocess,"Popen") as popen, patch.object(launch.win,"capture",return_value=0):
                for step in oracle.STEPS:
                    launch._child(base,step,base/"work")
                    args = popen.call_args.args[0]
                    self.assertEqual(args[1:9],["--background","--factory-startup","--disable-autoexec",
                        "--offline-mode","--threads","1","--python-exit-code","17"])
                    self.assertEqual(args[9:],["--python",str(base/"fixed/construction/blender"/
                                     (launch.SCRIPTS[step]+".py")),"--",str(base/"work")])
                    env = popen.call_args.kwargs["env"]
                    self.assertNotIn("PYTHONPATH",env)
                    for key in launch.native.ROOTS:
                        self.assertTrue(Path(env[key]).is_relative_to(base/("home-"+step)))
