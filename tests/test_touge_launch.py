"""Offline touge launcher tests. Never start a process."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from bridge.contracts import LabError
from lab import windows_touge_launch as launch
from mutation.contracts import revision


class Launch(TestCase):
    def test_closed_map(self):
        files = launch.pins()
        self.assertEqual(len(files), 23)
        self.assertEqual(revision(files), launch.FIXED_SHA)
        self.assertNotIn("construction/blender/mutate.py", files)
        self.assertIn("lab/windows_touge_worker.py", files)
        self.assertEqual(tuple(launch.SCRIPTS), ("create","source","mutate","candidate"))
        self.assertEqual(launch.SCRIPTS["mutate"], "lab/windows_touge_worker.py")

    def test_budget(self):
        m = 1024**2
        launch.capacity(2, 1769415747, 1280*m, 256*m, 96*m, 1280*m)
        for i in range(6):
            args = [2,1769415747,1280*m,256*m,96*m,1280*m]
            args[i] += 1 if i != 5 else -1
            with self.subTest(i=i), self.assertRaises(LabError):
                launch.capacity(*args)

    def test_process_denials(self):
        with TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            trial = launch._Trial(base,None,{},99)
            with patch.object(launch, "_child") as child:
                for mode in ("mutate","candidate","corrupt","recovery","source"):
                    with self.assertRaises(LabError):
                        trial._run(mode,base / mode,{})
                with self.assertRaises(LabError):
                    trial.stage(base, "corrupt", {}, base, 60)
                child.assert_not_called()

    def test_probe_and_transcript(self):
        path = Path("worker")
        raw = (launch.oracle.SAVE + launch.oracle.BANNER).encode()
        launch.result("create",path,100,0,raw,99,{})
        for pid, code, data in [(99,0,raw),(100,17,raw),(100,0,raw+b"Warning"),
                                (True,0,raw),(100,0,b"")]:
            with self.assertRaises(LabError):
                launch.result("create",path,pid,code,data,99,{})
        with self.assertRaises(LabError):
            launch.result("create",path,100,0,raw,99,{"source":{"pid":100}})

    def test_stage_and_final_inventory(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve() / "EXAMPLE_LAB" / "FIXTURE"
            here = root / "fixture-checkout/lab"
            here.mkdir(parents=True)
            for name in ("__init__.py", "contracts.py"):
                (here / name).touch()
            (root / "synthetic").mkdir()
            (root / "engineering_artifacts").mkdir()
            (root / "synthetic/sizes.json").write_bytes(b"{}")
            fake = SimpleNamespace(flags=SimpleNamespace(isolated=True, no_site=True,
                                   dont_write_bytecode=True, optimize=0),
                                   platform="win32", executable="python")
            from contextlib import ExitStack, nullcontext
            import hashlib
            with ExitStack() as stack:
                def swap(obj, name, value):
                    stack.enter_context(patch.object(obj, name, value))
                from lab import windows_runtime_census as census
                order = []
                def source(*args):
                    order.append("source")
                    return nullcontext({"files":6790})
                def staged(path, *_):
                    self.assertEqual(path.name,"runtime")
                    order.append("stage")
                    return {"files":6514}
                swap(census,"source",source)
                swap(census,"staged",staged)
                swap(launch,"HERE",here)
                swap(launch,"sys",fake)
                swap(Path,"cwd",lambda:here.parent)
                swap(launch,"digest",lambda _:launch.win.PYTHON)
                swap(launch,"ctypes",Mock())
                launch.ctypes.windll.shell32.IsUserAnAdmin.return_value = False
                swap(launch.win,"SIZES",hashlib.sha256(b"{}").hexdigest())
                swap(launch.win,"validate_plan",lambda *_:launch.win.TOTAL)
                swap(launch.win,"join_job",Mock())
                swap(launch.win,"Custody",lambda:nullcontext(Mock(folders=set())))
                def copy_size(src, dst, length, digest):
                    self.assertIs(type(length), int)
                swap(launch.win,"copy_verified",copy_size)
                # Exercise the real guard and staging order with disposable paths.
                # The mock custody object models handle checks only.
                pool = root / "engineering_artifacts/inspection/probe-staging"
                pool.mkdir(parents=True)
                for name in ("verified", "quarantined"):
                    (pool/name/"tx/authority").mkdir(parents=True)
                    (pool/name/"tx/authority/journal.sqlite").touch()
                prior = pool / "verified/inspection.json"
                prior.touch()
                swap(launch,"admission",lambda _:prior)
                swap(launch,"RETAINED",0)
                private = root / "synthetic"
                folder = private / "fixture-receipts"
                folder.mkdir()
                for name in ("before.json","after.json"):
                    (folder / name).touch()
                archive = private / "fixture-archive"
                archive.mkdir()
                (archive/"candidate.blend").touch()
                (private/"fixture-proof.json").write_bytes(
                    b'{"payload":{"project_relative":"candidate.blend"}}')
                def probe(base, *_):
                    self.assertEqual(order,["source","stage"])
                    order.append("probe")
                    (base / "home-probe").mkdir()
                    return dict(pid=123)
                swap(launch,"launch_probe",probe)
                swap(launch,"freeze",lambda *_:{"lab/x":"test"})
                swap(launch.native,"inventory",lambda path:{"lab/x":"test"} if path.name=="fixed" else {})
                class Index(dict):
                    def __len__(self):
                        return 6514
                swap(launch.win,"runtime_index",lambda _:Index())
                with launch._stage("a"*64) as (base, _, probe, fixed):
                    self.assertEqual(probe["pid"],123)
                    self.assertEqual(base.parent.name,"probe-staging")
                self.assertTrue((base / "VERIFIED").is_file())

    def test_synthetic_journal_with_simulated_workers(self):
        self.simulated(False)

    def test_refusal_no_sixth_worker_or_recovery_copy(self):
        self.simulated(True)

    def simulated(self, fail):
        from unittest.mock import Mock
        from tests.test_windows_touge import Touge
        from construction import validation
        from mutation.storage import write
        import json

        sample = Touge()
        self.addCleanup(sample.doCleanups)
        sample.setUp()

        calls = []
        def simulate(base, step, folder):
            calls.append(step)
            if fail and step == "mutate":
                raise LabError("simulated stop")
            (base / ("home-" + step)).mkdir()
            pid = 101 + list(launch.SCRIPTS).index(step)
            data = json.loads((folder / "job.json").read_bytes())
            log = "" if step == "create" else (
                f'00:00.500  blend            | Read blend: "{folder / "input.blend"}"\n')
            if step in ("create", "mutate"):
                (folder / "candidate.blend").write_bytes(("simulated " + step).encode())
                log += launch.oracle.SAVE
            else:
                before = sample.before
                snapshot = before if step == "source" else sample.after
                report = (validation.qualify_source(before) if step == "source" else
                          validation.validate(before, snapshot, launch.parse_request(data["request"])))
                write(folder / "snapshot.json", snapshot)
                write(folder / "validation.json", dict(report, pid=pid, input_sha256=data["input_sha256"]))
            (folder / "combined.log").write_bytes((log + launch.oracle.BANNER).encode())
            return pid, 0

        with TemporaryDirectory() as folder, patch.object(launch, "_child", simulate):
            base = Path(folder).resolve()
            (base / "fixed").mkdir()
            trial = launch._Trial(base, Mock(), {}, 100)
            if fail:
                with self.assertRaises(LabError):
                    trial.run()
                self.assertEqual(calls, ["create","source","mutate"])
                self.assertFalse(list(base.rglob("recovery-*")))
                store = trial.Store(base / "tx/authority")
                approval = store.read("approval",trial.request.approval_id)
                self.assertEqual(store.read("transaction",approval["transaction"])["state"],"blocked")
                return
            tx = trial.run()
            self.assertEqual(tx["state"], "awaiting_review")
            self.assertEqual(tx["request"]["plan_id"], "touge001")
            self.assertEqual(tx["approval"]["state"], "consumed")
            self.assertEqual(tuple(trial.records), launch.oracle.STEPS)
            with self.assertRaises(LabError):
                trial.stage(base, "mutate", {}, base, 60)

    def test_probe_home_is_charged(self):
        with TemporaryDirectory() as folder:
            base = Path(folder).resolve()
            (base / "tx").mkdir()
            home = base / "home-probe"
            home.mkdir()
            (home / "cache").write_bytes(b"test")
            with patch.object(launch,"capacity") as check:
                launch._Trial(base,None,{},100)._budget()
                self.assertEqual(check.call_args.args[3],4)

    def test_failed_state_denies_recovery_copy(self):
        from unittest.mock import Mock
        store = Mock()
        store.unfinished.return_value = [{"state":"failed"}]
        with patch.object(launch.host, "inputs", return_value=(store,None,None,None)):
            with self.assertRaises(LabError):
                launch._Trial(None,None,{},1).inputs(None,launch.FIXTURE)

    def test_retained_drift(self):
        with TemporaryDirectory() as folder:
            pool = Path(folder).resolve()
            a,b,stage = [pool/n for n in ("a","b","stage")]
            for path in (a,b,stage):
                path.mkdir()
            with patch.object(launch, "RETAINED", 0):
                launch.pair_check(pool,{a,b},stage)
                (a/"unexpected").write_bytes(b"extra")
                with self.assertRaises(LabError):
                    launch.pair_check(pool,{a,b},stage)
                (pool/"third").mkdir()
                with self.assertRaises(LabError):
                    launch.pair_check(pool,{a,b},stage)


class PublicSnapshot(TestCase):
    def test_unbound_public_entry(self):
        with self.assertRaisesRegex(LabError, "Live entry disabled"):
            launch.reviewed_touge("a"*64)
