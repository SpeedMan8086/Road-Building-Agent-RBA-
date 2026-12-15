"""STAB-06 Windows workstation regressions. No Blender or add-on imports."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.contracts import LabError
from mutation.storage import check_storage
from scripts.inventory_local_addons import inventory


class WorkstationTests(unittest.TestCase):
    def test_manifest_metadata_without_import(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        module = root / "sample"
        module.mkdir()
        (module / "__init__.py").write_text("raise RuntimeError('never import')")
        manifest = module / "blender_manifest.toml"
        manifest.write_text('id = "sample"\nversion = "1.2.3"\nlicense = ["SPDX:MIT"]\n'
                            'wheels = ["./wheels/sample.whl"]\n')
        records = inventory([root])["addons"]
        self.assertEqual(len(records), 2)
        entry, = (r for r in records if r["local_path"] == str(manifest))
        self.assertEqual(entry["metadata"], {"id": "sample", "version": "1.2.3",
                         "license": ["SPDX:MIT"], "wheels": ["./wheels/sample.whl"]})

    @unittest.skipUnless(os.name == "nt", "Windows junction fixture")
    def test_storage_rejects_junction(self):
        import _winapi
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        workspace, sibling = root / "work", root / "sibling"
        workspace.mkdir()
        sibling.mkdir()
        link = workspace / "alias"
        _winapi.CreateJunction(str(sibling), str(link))
        try:
            self.assertTrue(link.is_junction())
            with self.assertRaises(LabError):
                check_storage(workspace)
        finally:
            link.rmdir()
        self.assertTrue(sibling.is_dir())

    def test_utf8_bom_module_metadata(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root / "sample.py").write_text("bl_info = {'name': 'Example'}", encoding="utf-8-sig")
        entry, = inventory([root])["addons"]
        self.assertEqual(entry["metadata"], {"name": "Example"})
