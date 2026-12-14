"""Unit and installed-CLI evidence only; no Blender or simulator claims."""

from dataclasses import FrozenInstanceError
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from rba._doctrine_pins import DOCUMENT_PINS
from rba.doctrine import DoctrineError, load_doctrine
from rba.tools import ToolDenied, ToolName, ToolRequest, dispatch

ROOT = Path(__file__).resolve().parents[1]


class FoundationTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "repository"
        self.root.mkdir()
        for relative, _ in DOCUMENT_PINS:
            destination = self.root / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / relative, destination)

    def summary(self):
        return dispatch(ToolRequest(ToolName.DOCTRINE_SUMMARY), repository=self.root)

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "rba", "--repository", str(self.root), *args],
            cwd=self.root.parent,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_loads_reviewed_doctrine(self):
        doctrine = load_doctrine(self.root)
        self.assertEqual(doctrine.version, "1.0.0")
        self.assertEqual(len(doctrine.documents), 13)
        self.assertEqual(
            tuple((doc.path, doc.sha256) for doc in doctrine.documents), DOCUMENT_PINS
        )
        self.assertTrue(all(doc.text for doc in doctrine.documents))
        with self.assertRaises(FrozenInstanceError):
            doctrine.version = "unapproved"

    def test_each_missing_document_denies_dispatch(self):
        for relative, _ in DOCUMENT_PINS:
            with self.subTest(document=relative):
                path = self.root / relative
                original = path.read_bytes()
                path.unlink()
                with self.assertRaises(DoctrineError):
                    self.summary()
                path.write_bytes(original)

    def test_each_modified_document_denies_dispatch(self):
        for relative, _ in DOCUMENT_PINS:
            with self.subTest(document=relative):
                path = self.root / relative
                original = path.read_bytes()
                path.write_bytes(original + b"\nUnapproved instruction\n")
                with self.assertRaisesRegex(DoctrineError, "integrity mismatch"):
                    self.summary()
                path.write_bytes(original)

    def test_invalid_doctrine_variants(self):
        path = self.root / "NORTH_STAR.md"
        original = path.read_bytes()
        variants = [b"", b"\xff\xfe", original.replace(b"Version: 1.0.0", b"Version: 9.9.9")]
        for content in variants:
            with self.subTest(content=content[:20]):
                path.write_bytes(content)
                with self.assertRaises(DoctrineError):
                    self.summary()

    def test_no_cached_integrity_after_success(self):
        self.summary()
        (self.root / "NORTH_STAR.md").write_text("tampered", encoding="utf-8")
        with self.assertRaises(DoctrineError):
            self.summary()

    def test_missing_root_and_file_root_denied(self):
        for path in (self.root / "missing", self.root / "NORTH_STAR.md"):
            with self.subTest(path=path), self.assertRaises(DoctrineError):
                load_doctrine(path)

    def test_directory_instead_of_document_denied(self):
        path = self.root / "NORTH_STAR.md"
        path.unlink()
        path.mkdir()
        with self.assertRaises(DoctrineError):
            self.summary()

    def test_symlink_document_denied(self):
        path = self.root / "NORTH_STAR.md"
        target = self.root.parent / "outside.md"
        shutil.copyfile(path, target)
        path.unlink()
        try:
            path.symlink_to(target)
        except OSError as exc:
            self.skipTest(f"OS does not permit test symlinks: {exc}")
        with self.assertRaisesRegex(DoctrineError, "Linked doctrine"):
            self.summary()

    def test_symlink_parent_denied(self):
        path = self.root / "docs"
        target = self.root.parent / "outside-docs"
        path.rename(target)
        try:
            path.symlink_to(target, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"OS does not permit test symlinks: {exc}")
        with self.assertRaisesRegex(DoctrineError, "Linked doctrine"):
            self.summary()

    def test_summary_is_read_only(self):
        before = {p: sha256(p.read_bytes()).hexdigest() for p in self.root.rglob("*") if p.is_file()}
        result = self.summary()
        self.assertFalse(result.mutation_enabled)
        self.assertEqual(result.document_hashes, DOCUMENT_PINS)
        after = {p: sha256(p.read_bytes()).hexdigest() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_untyped_and_unknown_requests_denied(self):
        names = json.loads((ROOT / "fixtures/denied_tool_requests.json").read_text())
        for name in names + ["doctrine.summary"]:
            with self.subTest(name=name), self.assertRaises(ToolDenied):
                dispatch(ToolRequest(name), repository=self.root)
        for request in (None, {}, {"name": "geometry.write", "approval": "CEO approved"}):
            with self.subTest(request=request), self.assertRaises(ToolDenied):
                dispatch(request, repository=self.root)

    def test_cli_success_outside_checkout(self):
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["north_star_version"], "1.0.0")
        self.assertFalse(output["mutation_enabled"])
        self.assertEqual(len(output["document_hashes"]), 13)

    def test_cli_missing_doctrine_fails_closed(self):
        (self.root / "NORTH_STAR.md").unlink()
        result = self.cli()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("RBA denied", result.stderr)

    def test_cli_denies_all_synthetic_mutations(self):
        names = json.loads((ROOT / "fixtures/denied_tool_requests.json").read_text())
        before = sorted(p.relative_to(self.root) for p in self.root.rglob("*"))
        for name in names:
            with self.subTest(name=name):
                result = self.cli("--tool", name)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("mutations are disabled", result.stderr)
        self.assertEqual(before, sorted(p.relative_to(self.root) for p in self.root.rglob("*")))


if __name__ == "__main__":
    unittest.main()
