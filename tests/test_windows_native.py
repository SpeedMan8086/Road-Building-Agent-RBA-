"""Trusted native ENG-002 profile oracles. No Blender invocation here."""
from pathlib import Path
import tempfile
import unittest

from lab.contracts import LabError, digest
from lab import windows_native as native


class NativeProfile(unittest.TestCase):
    def test_exact_inputs(self):
        for name, sha in native.INPUTS.items():
            self.assertEqual(digest(Path(native.__file__).parent / name), sha)

    def test_stage_paths_and_environment(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp).absolute()
            env = native.environment(work, work / "runtime")
            for key in native.ROOTS:
                self.assertTrue(Path(env[key]).is_relative_to(work))
                self.assertTrue(Path(env[key]).is_dir())
            self.assertFalse({"PYTHONPATH", "PYTHONHOME", "BLENDER_SYSTEM_SCRIPTS"} & env.keys())
            with self.assertRaises(FileExistsError):
                native.environment(work, work / "runtime")

    def test_fixed_arguments(self):
        for case in ("nominal", "coordinate_shift"):
            args = native.command(Path("work"), "create", case)
            self.assertEqual(args[-1], case)
            self.assertIn("--offline-mode", args)
            self.assertIn("--factory-startup", args)
            self.assertIn("--disable-autoexec", args)
            self.assertNotIn("--python-use-system-env", args)
        for stage, token in (("create", "../x"), ("verify", "0"*63), ("custom", "nominal")):
            with self.assertRaises(LabError):
                native.command(Path("work"), stage, token)

    def test_negative_requires_specific_failure(self):
        error = "ValueError: Synthetic road validation failed: coordinates"
        native.diagnostics("coordinate_shift", 17, ["coordinates"], error)
        native.diagnostics("nominal", 0, [], "Blender quit")
        for values in (("nominal", 17, [], ""), ("nominal", 0, [], "Traceback"),
                       ("coordinate_shift", 17, [], error),
                       ("coordinate_shift", 0, ["coordinates"], error),
                       ("coordinate_shift", 17, ["coordinates"], "unrelated"),
                       ("coordinate_shift", 17, ["coordinates", "units"], error)):
            with self.assertRaises(LabError):
                native.diagnostics(*values)

    def test_sentinel_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).absolute()
            p = root / "fixed"
            p.write_bytes(b"before")
            before = native.inventory(root)
            p.write_bytes(b"after!")
            self.assertNotEqual(before, native.inventory(root))
            with self.assertRaises(LabError):
                native.inventory(root, maximum=5)
