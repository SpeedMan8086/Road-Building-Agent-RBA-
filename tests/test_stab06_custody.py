"""Private synthetic files, never launch Blender."""
from pathlib import Path
import hashlib
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab import windows_profile as p
from lab.contracts import LabError


class Custody(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.src = self.root / "source"
        self.src.write_bytes(b"abc")
        self.dst = self.root / "target"
        self.sha = hashlib.sha256(b"abc").hexdigest()

    def test_source_alias(self):
        alias = self.root / "alias"
        alias.hardlink_to(self.src)
        with self.assertRaises(LabError):
            p.copy_verified(self.src, self.dst, 3, self.sha)
        self.assertFalse(self.dst.exists())

    def test_growing_source(self):
        original = p.open_input

        def grow(path, size):
            stream = original(path, size)
            with path.open("ab") as writer:
                writer.write(b"excess")
            return stream

        with patch.object(p, "open_input", side_effect=grow), self.assertRaises(LabError):
            p.copy_verified(self.src, self.dst, 3, self.sha)
        self.assertLessEqual(self.dst.stat().st_size if self.dst.exists() else 0, 3)

    def test_complete_and_mismatch(self):
        p.copy_verified(self.src, self.dst, 3, self.sha)
        self.assertEqual(self.dst.read_bytes(), b"abc")
        with self.assertRaises(FileExistsError):
            p.copy_verified(self.src, self.dst, 3, self.sha)
        with self.assertRaises(LabError):
            p.copy_verified(self.src, self.root / "other", 3, "0"*64)

    def test_quarantine(self):
        with self.assertRaises(LabError):
            with p.staging(self.root) as work:
                p.copy_verified(self.src, work / "test", 3, "0"*64)
        self.assertTrue((work / "QUARANTINED").exists())
        self.assertFalse((work / "VERIFIED").exists())

    @unittest.skipUnless(os.name == "nt", "Windows sharing semantics")
    def test_replacement_denied_through_launch(self):
        folder = self.root / "runtime"
        folder.mkdir()
        staged = folder / "probe.py"
        staged.write_bytes(b"abc")
        with p.Custody() as custody:
            custody.directory(folder)
            custody.file(staged, 3, self.sha)
            self.assertEqual(staged.read_bytes(), b"abc")
            for operation in (lambda: self.src.replace(staged), lambda: staged.write_bytes(b"x"),
                              lambda: folder.rename(self.root / "moved")):
                with self.assertRaises(OSError):
                    operation()
        staged.write_bytes(b"xyz")
        with p.Custody() as custody, self.assertRaises(LabError):
            custody.file(staged, 3, self.sha)
