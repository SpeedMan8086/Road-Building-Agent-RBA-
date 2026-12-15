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
