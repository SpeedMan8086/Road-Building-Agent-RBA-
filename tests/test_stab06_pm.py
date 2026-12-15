"""PM review 6344803972. Synthetic metadata and staging only."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab import windows_profile as profile
from lab.contracts import LabError
from scripts import inventory_local_addons as reader


class Corrections(unittest.TestCase):
    def setUp(self):
        self.base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.root = self.base / "approved"
        self.root.mkdir()

    def test_bad_literals_preserve_good_entry(self):
        (self.root / "good.py").write_text("bl_info={'name':'ok','version':(1,2)}", encoding="utf-8-sig")
        for i, expr in enumerate(("b'bytes'", "{1}", "['wrong']", "True", "None",
                                  "'x'" + " 'x'" * 1024, r"'\ud800'")):
            (self.root / f"bad{i}.py").write_text("bl_info={'name':" + expr + "}")
        (self.root / "invalid.py").write_text("bl_info={'version':(1,True,3)}")
        result = reader.inventory([self.root])
        json.dumps(result, allow_nan=False)
        for record in result["addons"]:
            if record["module_candidate"] == "good":
                self.assertEqual(record["metadata"]["name"], "ok")
            else:
                self.assertEqual(record["metadata"], {})
                self.assertIn("unavailable", record["status"])

    def test_toml_field_types(self):
        for i, value in enumerate(('version=2026-01-01', 'license=["ok",1]', 'wheels=[["x"]]',
                                   'name=nan', 'id=true', 'website={name="x"}')):
            directory = self.root / str(i)
            directory.mkdir()
            (directory / "blender_manifest.toml").write_text(value)
        for item in reader.inventory([self.root])["addons"]:
            self.assertIn("unavailable", item["status"])
            self.assertEqual(item["metadata"], {})

    def test_cli_no_partial_or_overwrite(self):
        (self.root / "bad.py").write_text("bl_info={'name':b'example'}")
        output = self.base / "inventory.json"
        cmd = [sys.executable, "-I", "-B", str(ROOT / "scripts/inventory_local_addons.py"),
               "--root", str(self.root), "--output", str(output)]
        first = subprocess.run(cmd, capture_output=True, timeout=10)
        self.assertEqual(first.returncode, 0, first.stderr)
        raw = output.read_bytes()
        self.assertIn("unavailable", json.loads(raw)["addons"][0]["status"])
        self.assertNotEqual(subprocess.run(cmd, capture_output=True, timeout=10).returncode, 0)
        self.assertEqual(output.read_bytes(), raw)

    def test_publication_limits(self):
        output = self.base / "inventory.json"
        for item in (b"bad", "a" * (4 * 1024 * 1024 + 1)):
            with self.assertRaises(LabError):
                reader.publish(output, {"invalid": item})
            self.assertFalse(output.exists())

    def test_hardlink_denied(self):
        marker = self.base / "sibling"
        marker.write_text("bl_info={'name':'outside'}")
        (self.root / "sample.py").hardlink_to(marker)
        with self.assertRaises(LabError):
            reader.inventory([self.root])

    def substitute(self, kind):
        path = self.root / "sample.py"
        path.write_text("bl_info={'name':'inside'}")
        marker = self.base / "sibling"
        marker.write_text("bl_info={'name':'outside'}")
        original = reader.regular_file

        def swap(name, limit):
            result = original(name, limit)
            path.unlink()
            if kind == "link":
                path.symlink_to(marker)
            else:
                marker.rename(path)
            return result

        with patch.object(reader, "regular_file", side_effect=swap) as hook:
            with self.assertRaises(LabError):
                reader.inventory([self.root])
            hook.assert_called_once()

    def test_regular_substitution(self):
        self.substitute("regular")

    @unittest.skipIf(os.name == "nt", "Linux link substitution oracle")
    def test_link_substitution(self):
        self.substitute("link")

    @unittest.skipUnless(os.name == "nt", "Windows reparse fixture")
    def test_junction_in_scope(self):
        import _winapi
        sibling = self.base / "other"
        sibling.mkdir()
        (sibling / "__init__.py").write_text("bl_info={'name':'outside'}")
        link = self.root / "module"
        _winapi.CreateJunction(str(sibling), str(link))
        try:
            with self.assertRaises(LabError):
                reader.inventory([self.root])
        finally:
            link.rmdir()

    def test_oversize_before_allocation(self):
        src = self.root / "sample"
        src.write_bytes(b"x" * 131072)
        dst = self.base / "staged"
        with self.assertRaises(LabError):
            profile.copy_verified(src, dst, 4, "0" * 64)
        self.assertFalse(dst.exists())

    def test_canonical_paths_and_budget(self):
        for value in ("../other", "/abs", "C:relative", "a//b", "a/./b", "file:stream",
                      "a\\b", "NUL.txt", "x. ", "a/../b", "CON", "x."):
            with self.subTest(value=value), self.assertRaises(LabError):
                profile.validate_plan({value: "a"*64}, {value: 10})
        with self.assertRaises(LabError):
            profile.validate_plan({"a":"0"*64, "A":"0"*64}, {"a":1, "A":1})
        files = {str(i): "0"*64 for i in range(10)}
        with self.assertRaises(LabError):
            profile.validate_plan(files, {key: 100000000 for key in files})
        for size in (-1, True, 127372249):
            with self.assertRaises(LabError):
                profile.validate_plan({"x":"a"*64}, {"x":size})

    def test_evidence_has_reviewed_revision(self):
        ledger = json.loads((ROOT / "reports/STAB-006_WINDOWS.json").read_bytes())
        self.assertIn("908f5c0b7f1430d961a048b981584f72a309b355", ledger["history"])
        self.assertEqual(ledger["history"]["908f5c0b7f1430d961a048b981584f72a309b355"]
                         ["local"]["passed"], 192)

    def test_blank_optional_metadata(self):
        (self.root / "sample.py").write_text("bl_info={'name':'ok','author':'','doc_url':''}")
        record, = reader.inventory([self.root])["addons"]
        self.assertEqual(record["metadata"], {"name": "ok"})
