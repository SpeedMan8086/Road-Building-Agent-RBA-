"""STAB-04 independent negative cases using only disposable files."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.contracts import bounded_hash, bounded_json
from lab.contracts import LabError


class InputBounds(unittest.TestCase):
    def setUp(self):
        self.path = Path(self.enterContext(tempfile.TemporaryDirectory())) / "sample"

    def test_shared_input(self):
        self.path.write_bytes(b"{}")
        alias = self.path.with_suffix(".alias")
        alias.hardlink_to(self.path)
        for reader in bounded_json, bounded_hash:
            with self.subTest(reader=reader.__name__), self.assertRaises(LabError):
                reader(alias, 128)
        self.assertEqual(self.path.read_bytes(), b"{}")

    def test_numeric_overflow(self):
        self.path.write_bytes(b'{"x":1e999}')
        with self.assertRaises(LabError):
            bounded_json(self.path, 128)

    def test_recursion(self):
        self.path.write_bytes(b"[" * 5000 + b"]" * 5000)
        with self.assertRaises(LabError):
            bounded_json(self.path, 10000)

    def test_exact_limit(self):
        self.path.write_bytes(b"{}")
        self.assertEqual(bounded_json(self.path, 2), {})
        with self.assertRaises(LabError):
            bounded_json(self.path, 1)
