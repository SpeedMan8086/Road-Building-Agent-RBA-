"""Trusted native ENG-002 profile oracles. No Blender invocation here."""
from pathlib import Path
import tempfile
import unittest

from tests.test_native_logs import sample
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
        error = sample(Path("coordinate_shift"), "verify")
        native.diagnostics(Path("coordinate_shift"), "verify", 17, ["coordinates"], error)
        native.diagnostics(Path("nominal"), "verify", 0, [], sample(Path("nominal"), "verify"))
        for values in (("nominal", 17, [], ""), ("nominal", 0, [], "Traceback"),
                       ("coordinate_shift", 17, [], error),
                       ("coordinate_shift", 0, ["coordinates"], error),
                       ("coordinate_shift", 17, ["coordinates"], "unrelated"),
                       ("coordinate_shift", 17, ["coordinates", "units"], error)):
            with self.assertRaises(LabError):
                native.diagnostics(Path(values[0]), "verify", *values[1:])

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

    def test_measurement_oracle(self):
        fixture = native.load_fixture(Path(native.__file__).parent / "fixtures/road001.json",
                                      native.FIXTURE)
        report = dict(counts=fixture["expected_counts"], faces=fixture["expected_faces"],
                      vertices=[row[:] for row in fixture["expected_vertices"]],
                      max_coordinate_error_m=0)
        native.check_measurements(report, fixture, "nominal")
        with self.assertRaises(LabError):
            native.check_measurements(report, fixture, "coordinate_shift")
        report["vertices"][0][2] += 0.01
        report["max_coordinate_error_m"] = 0.01
        native.check_measurements(report, fixture, "coordinate_shift")
        for bad in (0.02, -0.01, float("nan")):
            report["vertices"][0][2] = bad
            with self.assertRaises(LabError):
                native.check_measurements(report, fixture, "coordinate_shift")

    def test_inventory_rejects_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).absolute()
            p = root / "fixed"
            p.write_bytes(b"original")
            (root / "alias").hardlink_to(p)
            with self.assertRaises(LabError):
                native.inventory(root)

    def test_case_contract_with_synthetic_records_only(self):
        from unittest.mock import Mock, patch
        from lab.contracts import write_json
        from lab.runner import CHECKS

        def simulate(work, stage, token):
            blend = work / "road001.blend"
            (work / stage).mkdir()
            (work / (stage + ".log")).touch(exist_ok=False)
            common = dict(stage=stage, schema_version=1, blend_path=str(blend))
            if stage == "create":
                blend.write_bytes(b"mock")
                write_json(work / "create.json", dict(common, pid=11, blend_sha256=digest(blend),
                           case=token, status="passed", size_bytes=4))
                return 11, 0, sample(work, stage)
            fixture = native.load_fixture(work / "fixture.json", native.FIXTURE)
            shift = work.name == "coordinate_shift"
            checks = dict.fromkeys(CHECKS, True)
            checks["coordinates"] = not shift
            points = fixture["expected_vertices"]
            points[0][2] += 0.01 if shift else 0
            write_json(work / "verify.json", dict(common, pid=12, blend_sha256=token,
                       checks=checks, errors=["coordinates"] if shift else [],
                       vertices=points, faces=fixture["expected_faces"],
                       counts=fixture["expected_counts"], max_coordinate_error_m=.01 if shift else 0,
                       status="failed" if shift else "passed"))
            if shift:
                return 12, 17, sample(work, stage)
            for name in native.VIEWS:
                (work / name).write_bytes(b"mock")
            return 12, 0, sample(work, stage)

        with tempfile.TemporaryDirectory() as tmp, patch.object(native, "run_process", simulate):
            base = Path(tmp).absolute()
            fixtures = base / "fixed/lab/fixtures"
            fixtures.mkdir(parents=True)
            source = Path(native.__file__).parent / "fixtures/road001.json"
            (fixtures / source.name).write_bytes(source.read_bytes())
            for case, code in (("nominal", 0), ("coordinate_shift", 17)):
                result = native.one_case(base, case, Mock())
                self.assertEqual(result["exit_code"], code)
                with self.assertRaises(FileExistsError):
                    native.one_case(base, case, Mock())
