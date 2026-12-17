"""Simulated 4.3.2 storage contract only. Actual reopen is a separate gate."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import Mock, patch
from bridge.contracts import LabError
from construction.blender import cloud_source as cloud


class CloudSource(TestCase):
    def test_retention_and_refusal(self):
        for names in (["Material","Sentinel_Material"], ["Material","Sentinel_Material","Dots Stroke"]):
            mats = [NS(name=n, use_fake_user=False) for n in names]
            scene = {}
            bpy = Mock()
            bpy.context.scene = scene
            bpy.data.scenes = [scene]
            bpy.app.version = (4,3,2)
            bpy.data.materials = mats
            def save(*, filepath, check_existing):
                self.assertTrue(check_existing)
                Path(filepath).write_bytes(b"synthetic")
                return {"FINISHED"}
            bpy.ops.wm.save_as_mainfile.side_effect = save
            with patch.dict(sys.modules, {"bpy":bpy}), patch.object(cloud,"sys",NS(platform="linux")), TemporaryDirectory() as d:
                root = Path(d).resolve()
                cloud.save_source(root)
                bpy.data.libraries.write.assert_not_called()
                self.assertFalse(any(m.use_fake_user for m in mats))
                cloud.retention(bpy,creating=False)
                with self.assertRaises(LabError):
                    cloud.save_source(root)
                with self.assertRaises(LabError):
                    cloud.retention(bpy,creating=True)
                slot = cloud.PREFIX+"Material"
                for bad in (mats[1], None):
                    scene[slot] = bad
                    with self.assertRaises(LabError):
                        cloud.retention(bpy,creating=False)
                del scene[slot]
                with self.assertRaises(LabError):
                    cloud.retention(bpy,creating=False)
                scene.clear()
                bpy.app.version = (4,3,3)
                with self.assertRaises(LabError):
                    cloud.retention(bpy,creating=True)

    def test_linux_inspection_entrypoints(self):
        """Run the real scripts with simulated Blender state and in-memory IO."""
        import json
        import os
        import runpy
        from tests.test_visual_source import fixture, construction, boundary, geo, references

        root = Path(__file__).resolve().parents[1]
        for module in (construction, boundary, geo, references):
            package = module.__name__.split(".")[0]
            script = root / package / "blender" / "inspect.py"
            source = json.loads(json.dumps(fixture(module)))
            job = dict(mode="source", input_sha256="a"*64)
            stock = NS(name="Material")
            scene = {cloud.PREFIX + "Material": stock}
            bpy = NS(app=NS(version=(4, 3, 2)), context=NS(scene=scene),
                     data=NS(scenes=[scene], materials=[stock, NS(name="Sentinel_Material")]))
            io = NS(job=lambda: (root, job), open_input=Mock(), write=Mock())
            snapshot = NS(capture=Mock(return_value=source))
            modules = {"bpy": bpy, "mutation.blender.common": io, "mutation.blender.snapshot": snapshot}
            with self.subTest(package=package), patch.dict(sys.modules, modules), \
                    patch.object(sys, "platform", "linux"), patch.object(sys, "path", sys.path[:]), \
                    patch.object(sys, "dont_write_bytecode", True):
                runpy.run_path(str(script))
                io.open_input.assert_called_once_with(root, job)
                snapshot.capture.assert_called_once_with(construction=True)
                expected = module.qualify_source(source)
                self.assertEqual(expected["status"], "passed")
                self.assertEqual(io.write.call_count, 2)
                self.assertEqual(io.write.call_args_list[0].args, (root, "snapshot.json", source))
                self.assertEqual(io.write.call_args_list[1].args, (
                    root, "validation.json", dict(expected, pid=os.getpid(), input_sha256=job["input_sha256"])))
                io.write.reset_mock()
                scene.clear()
                with self.assertRaisesRegex(LabError, "Unexpected retention slots"):
                    runpy.run_path(str(script))
                io.write.assert_not_called()
