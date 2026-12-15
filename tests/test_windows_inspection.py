"""Offline Windows preparation. No Blender, user data or installed add-ons."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
from types import SimpleNamespace
import importlib.util
import sys

from lab import windows_inspection as profile
from lab.contracts import LabError, digest, read_json
from mutation.storage import write
from tests.test_mutation import snapshot

ROOT = Path(__file__).resolve().parents[1]


class WindowsInspection(unittest.TestCase):
    def test_pinned_inputs(self):
        pins = profile.pins()
        self.assertEqual(len(pins), 13)
        for name, sha in pins.items():
            self.assertEqual(digest(ROOT / name), sha)
        self.assertEqual(set(profile.SCRIPTS.values()), {
            "bridge/blender/inspect_scene.py", "mutation/blender/create_guard.py",
            "mutation/blender/corrupt.py", "mutation/blender/inspect.py"})

    def test_windows_guard_writer(self):
        # Offline API spy. Model the previously observed loss of unreferenced material.
        spec = importlib.util.spec_from_file_location("guard_io", ROOT / "mutation/blender/common.py")
        worker = importlib.util.module_from_spec(spec)
        bpy = Mock()
        with patch.dict(sys.modules, {"bpy": bpy}):
            spec.loader.exec_module(worker)
        worker.sys = SimpleNamespace(platform="win32")
        orphan = SimpleNamespace(name="Material", use_fake_user=False, users=0)
        protected = SimpleNamespace(name="Protected_Material", use_fake_user=False, users=1)
        bpy.data.materials = [orphan, protected]
        def save(*, filepath, check_existing):
            self.assertTrue(check_existing)
            self.assertEqual(Path(filepath).name, "candidate.blend")
            keep = [m.name for m in bpy.data.materials if m.users or m.use_fake_user]
            Path(filepath).write_text(",".join(keep))
            return {"FINISHED"}
        bpy.ops.wm.save_as_mainfile.side_effect = save
        for creating in (True, False):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                worker.save_guard(root, creating=creating)
                self.assertEqual((root/"candidate.blend").read_text(), "Material,Protected_Material")
                self.assertFalse(protected.use_fake_user)
                with self.assertRaises(LabError):
                    worker.save_guard(root, creating=creating)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            orphan.use_fake_user = False
            with self.assertRaises(LabError):
                worker.save_guard(root, creating=False)
            self.assertFalse(orphan.use_fake_user)
            orphan.use_fake_user = True
            bpy.ops.wm.save_as_mainfile.side_effect = None
            bpy.ops.wm.save_as_mainfile.return_value = {"CANCELLED"}
            with self.assertRaises(LabError):
                worker.save_guard(root, creating=False)
            bpy.data.libraries.write.assert_not_called()
            worker.sys = SimpleNamespace(platform="linux")
            with patch.object(worker, "save") as cloud:
                worker.save_guard(root, creating=True)
                cloud.assert_called_once_with(root)

    def test_no_fallback_or_wrong_order(self):
        with self.assertRaises(LabError), profile.native._stage("arbitrary"):
            self.fail()
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "fixed").mkdir()
            trial = profile._Trial(base, None, {"missing": "x"})
            with patch.object(profile.subprocess, "Popen") as launch:
                for step in ("corrupt", "read", "read", "recovery", "unknown"):
                    with self.assertRaises(LabError):
                        trial._run(step, base, {}, None)
                launch.assert_not_called()

    def test_unverified_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            parent = base / "engineering_artifacts/native/probe-staging"
            parent.mkdir(parents=True)
            with self.assertRaises(LabError):
                profile.original(base)
            folder = parent / "one"
            folder.mkdir()
            (folder / "VERIFIED").touch()
            (folder / "native.json").write_bytes(b"{}")
            with self.assertRaises(LabError):
                profile.original(base)
            (parent / "two").mkdir()
            with self.assertRaises(LabError):
                profile.original(base)

    def test_logs(self):
        work = Path("lab inputs")
        banner = "Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)\n\nBlender quit\n"
        head = f'00:00.123  blend            | Read blend: "{work / "input.blend"}"\n'
        for step, script in profile.SCRIPTS.items():
            lines = (ROOT / script).read_text().splitlines()
            trace = ""
            if step in ("limit", "candidate"):
                trace = "Traceback (most recent call last):\r\n"
                if step == "limit":
                    # Embedded 3.13 suppresses carets for a simple name assigned the entire call.
                    trace += (f'  File "{script}", line 121, in <module>\r\n    {lines[120].strip()}\r\n'
                              f'  File "{script}", line 39, in inspect\r\n    {lines[38].strip()}\r\n'
                              f"lab.contracts.LabError: {profile.LIMIT_ERROR}\r\n")
                else:
                    line = lines[21]
                    offset = line.index("raise")
                    trace += (f'  File "{script}", line 22, in <module>\r\n    {line}\r\n'
                              + " "*(offset+4) + "^"*(len(line)-offset) + "\r\n"
                              + "lab.contracts.LabError: Independent rejection: ['protected_stored_semantics']\r\n")
                trace += f"\nError: script failed, file: '{script}', exiting.\n"
            rc = 17 if trace else 0
            if step in ("create_guard", "corrupt"):
                trace = 'Info: Saved as "candidate.blend"\r\n'
                for wrong in ("", trace*2, trace.replace("candidate", "input")):
                    with self.subTest(step=step, wrong=wrong), self.assertRaises(LabError):
                        profile.transcript(step, script, work, 0, head+wrong+banner)
            output = head + trace + banner
            with self.assertRaises(LabError):
                profile.transcript(step, script, work, rc,
                                   head+"Warning: Library file, loading empty scene\n"+trace+banner)
            profile.transcript(step, script, work, rc, output)
            if step == "limit":
                altered = output.replace("inspect(root)\r\n", "inspect(root)\r\n             ~~~~~~~^^^^^^\r\n")
                with self.assertRaises(LabError):
                    profile.transcript(step, script, work, rc, altered)
            for bad, code in [(output, 17-rc), (output, False), ("warning\n"+output, rc),
                              (head+trace+"extra\n"+banner, rc), (output+" ", rc),
                              (output.replace("input.blend", "other.blend"), rc)]:
                with self.assertRaises(LabError):
                    profile.transcript(step, script, work, code, bad)

    def test_source_material_retention(self):
        for materials in ([], [{"name":"Protected_Material","properties":{"use_fake_user":False}}],
                          [{"name":"Material","properties":{"use_fake_user":False}},
                           {"name":"Protected_Material","properties":{"use_fake_user":False}}]):
            with self.subTest(materials=materials), self.assertRaises(LabError):
                profile.check_guard_materials({"materials":materials})

    def challenge(self):
        # Measured 5.3.1 trial 3. Exact axis-aligned sentinel bounds, no Blender import.
        # Simulated child products only. Use the actual journal, checkpoint and rollback.
        spec = read_json(ROOT / "mutation/fixtures/span_expected.json")
        g = spec["guard"]
        baseline = snapshot()
        baseline["objects"].append(dict(name=g["object"], derived={}, materials=[g["material"]],
            properties=dict(location=g["location"]), collections=[g["collection"]], custom=g["custom_property"],
            mesh=dict(vertices=[dict(co=v) for v in g["vertices"]], uv=[dict(values=g["uv"])],
                      faces=[dict(indices=f) for f in g["faces"]])))
        baseline["materials"] = [
            dict(name="Material", properties=dict(use_fake_user=True)),
            dict(name=g["material"], properties=dict(use_fake_user=False))]
        sentinel = baseline["objects"][1]
        sentinel["properties"].update(dimensions=[2., 2., 0.], scale=[1., 1., 1.])
        sentinel["mesh"]["properties"] = dict(auto_texspace=True, use_auto_texspace=True,
                                              texspace_location=[1., 1., 0.], texspace_size=[1., 1., 1.])
        failed = deepcopy(baseline)
        for v, point in zip(failed["objects"][0]["mesh"]["vertices"], spec["expected_vertices"], strict=True):
            v["co"] = point
        failed["objects"][1]["mesh"]["vertices"][0]["co"][2] = 0.25
        guard = failed["objects"][1]
        guard["properties"]["dimensions"][2] = 0.25
        guard["mesh"]["properties"]["texspace_location"][2] = 0.125
        guard["mesh"]["properties"]["texspace_size"][2] = 0.125
        return baseline, failed

    def test_measured_guard_bounds(self):
        baseline, failed = self.challenge()
        original = deepcopy((baseline, failed))
        self.assertEqual(profile.validate(baseline, failed, changed=True)["errors"], profile.PROTECTED)
        profile.check_fault(baseline, failed)
        self.assertEqual((baseline, failed), original)

    def test_guard_collateral_refused(self):
        for field, stale, wrong in (("dimensions", 0., 0.2500001),
                                    ("texspace_location", 0., 0.1250001),
                                    ("texspace_size", 1., 0.1249999)):
            for which, axis, value in [(1, 2, stale), (1, 2, wrong), (0, 2, wrong), (1, 0, 3.)]:
                pair = self.challenge()
                obj = pair[which]["objects"][1]
                props = (obj if field == "dimensions" else obj["mesh"])["properties"]
                props[field][axis] = value
                with self.subTest(field=field, which=which, axis=axis, value=value), self.assertRaises(LabError):
                    profile.check_fault(*pair)
        for flag in ("auto_texspace", "use_auto_texspace"):
            pair = self.challenge()
            for snap in pair:
                snap["objects"][1]["mesh"]["properties"][flag] = False
            with self.subTest(flag=flag), self.assertRaises(LabError):
                profile.check_fault(*pair)
        pair = self.challenge()
        del pair[1]["objects"][1]["mesh"]["properties"]["texspace_size"]
        with self.assertRaises(LabError):
            profile.check_fault(*pair)
        baseline, failed = self.challenge()
        for bad in (0.24, 0, -0.25):
            altered = deepcopy(failed)
            altered["objects"][1]["mesh"]["vertices"][0]["co"][2] = bad
            with self.assertRaises(LabError):
                profile.check_fault(baseline, altered)
        altered = deepcopy(failed)
        altered["objects"][1]["materials"] = []
        with self.assertRaises(LabError):
            profile.check_fault(baseline, altered)

    def test_synthetic_host_transaction(self):
        baseline, failed = self.challenge()
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            trial = profile._Trial(base, None, {})
            trial.records = {"read": {}, "limit": {}}
            trial.next = "create_guard"

            def fake(step, root, job, source, before=None):
                self.assertEqual(trial.next, step)
                trial.next = None
                root.mkdir()
                pid = len(trial.records)+1
                if step in ("create_guard", "corrupt"):
                    (root / "candidate.blend").write_bytes(step.encode())
                else:
                    snap = failed if step == "candidate" else baseline
                    result = (profile.qualify_source(snap, True) if before is None
                              else profile.validate(before, snap, changed=step == "candidate"))
                    write(root / "snapshot.json", snap)
                    write(root / "validation.json", dict(result, pid=pid, input_sha256=job["input_sha256"]))
                trial.records[step] = dict(pid=pid, returncode=17 if step == "candidate" else 0, failure=None)
                return trial.records[step]

            with patch.object(trial, "_run", fake):
                tx = trial.recovery(base / "fake")
            self.assertEqual(tx["state"], "recovery_verified")
            self.assertEqual(tx["evidence"]["checkpoint_sha256"], tx["evidence"]["recovered_sha256"])
