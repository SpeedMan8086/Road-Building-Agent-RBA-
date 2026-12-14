"""Engineering unit tests; mocked subprocess outcomes are not Blender evidence."""

import copy
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.contracts import (LabError, digest, load_fixture, read_json, reject_links,
                           validate_fixture, workspace_file, write_json)
from lab.runner import (CHECKS, LAB, check_executable, controlled_environment,
                        execute_stage, run_lab, validate_probe, validate_result)


class LabContractTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.fixture = read_json(LAB / "fixtures/road001.json")
        self.manifest = read_json(LAB / "manifest.json")

    def test_fixture_exact_contract(self):
        data = load_fixture(LAB / "fixtures/road001.json", self.manifest["fixture_sha256"])
        self.assertEqual(len(data["stations"]), 11)
        self.assertEqual(data["expected_vertices"][:2], [[0, 2.9, 0], [0, -2.9, 0]])
        self.assertEqual(data["expected_vertices"][10:12], [[25, 8.3, 2.25], [25, 1.7, 1.75]])
        self.assertEqual(data["expected_vertices"][-2:], [[50, 12.9, 3.5], [50, 7.1, 3.5]])
        self.assertEqual(data["expected_faces"][0], [0, 1, 3, 2])
        self.assertEqual(data["expected_faces"][-1], [18, 19, 21, 20])

    def test_invalid_fixture_values_denied(self):
        for value in (float("nan"), float("inf"), "5", True):
            data = copy.deepcopy(self.fixture)
            data["stations"][0][0] = value
            with self.subTest(value=value), self.assertRaises(LabError):
                validate_fixture(data)
        for mutate in (lambda d: d["stations"].pop(), lambda d: d["stations"][0].__setitem__(3, 0),
                       lambda d: d["stations"][1].__setitem__(0, -1),
                       lambda d: d["expected_vertices"][0].__setitem__(2, 0.01),
                       lambda d: d["expected_faces"][0].reverse(),
                       lambda d: d.__setitem__("coordinate_tolerance_m", 1)):
            data = copy.deepcopy(self.fixture)
            mutate(data)
            with self.assertRaises(LabError):
                validate_fixture(data)

    def test_fixture_hash_mismatch_denied(self):
        with self.assertRaisesRegex(LabError, "hash mismatch"):
            load_fixture(LAB / "fixtures/road001.json", "0" * 64)

    def test_invalid_and_missing_json(self):
        path = self.root / "result.json"
        with self.assertRaises(LabError):
            read_json(path)
        for content in ("garbage", '{"x": NaN}', '{"x": 1, "x": 2}'):
            path.write_text(content, encoding="utf-8")
            with self.subTest(content=content), self.assertRaises(LabError):
                read_json(path)

    def test_existing_outputs_are_never_overwritten(self):
        path = workspace_file(self.root, "road001.blend")
        path.write_bytes(b"protected test sentinel")
        with self.assertRaises(LabError):
            workspace_file(self.root, "road001.blend")
        self.assertEqual(path.read_bytes(), b"protected test sentinel")
        with self.assertRaises(FileExistsError):
            write_json(path, {})

    def test_path_escape_and_alternate_stream_denied(self):
        for name in ("../escape", "sub/file", "sub\\file", "C:\\escape", "/tmp/escape", "a:stream", "..", ""):
            with self.subTest(name=name), self.assertRaises(LabError):
                workspace_file(self.root, name)
        for root in (Path("relative"), self.root / "..", self.root / "missing"):
            with self.subTest(root=root), self.assertRaises(LabError):
                workspace_file(root, "test.json")

    def test_symlink_workspace_denied(self):
        target = self.root / "real"
        target.mkdir()
        linked = self.root / "linked"
        try:
            linked.symlink_to(target, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"OS does not permit symlink fixture: {exc}")
        with self.assertRaises(LabError):
            workspace_file(linked, "output.json")

    def test_missing_and_wrong_executable(self):
        with self.assertRaisesRegex(LabError, "missing"):
            check_executable(self.root / "missing", self.manifest)
        fake = self.root / "not-blender"
        fake.write_text("not executable")
        with patch("lab.runner.platform.system", return_value="Linux"):
            with self.assertRaisesRegex(LabError, "SHA-256 mismatch"):
                check_executable(fake, self.manifest)

    def test_unpinned_platform_denied(self):
        fake = self.root / "blender.exe"
        fake.write_text("not executable")
        with patch("lab.runner.platform.system", return_value="Windows"):
            with self.assertRaisesRegex(LabError, "No reviewed"):
                check_executable(fake, self.manifest)

    def test_wrong_missing_malformed_probe(self):
        for text in ("", "RBA_LAB_PROBE=not json", "RBA_LAB_PROBE={}",
                     'RBA_LAB_PROBE={"blender_version":"9.0","embedded_python":"3.13.5","autoexec_enabled":false}'):
            with self.subTest(text=text), self.assertRaises(LabError):
                validate_probe(text, self.manifest)

    def test_environment_removes_inherited_secrets_and_user_paths(self):
        with patch.dict(os.environ, {"API_KEY": "synthetic-secret", "PYTHONPATH": "untrusted", "BLENDER_USER_SCRIPTS": "untrusted"}):
            env = controlled_environment(self.root)
        self.assertNotIn("API_KEY", env)
        self.assertNotIn("PYTHONPATH", env)
        self.assertEqual(env["BLENDER_USER_SCRIPTS"], str(self.root / "user-scripts"))

    def test_timeout_double_records_failure(self):
        with patch("lab.runner.subprocess.run", side_effect=subprocess.TimeoutExpired("blender", 1, output=b"partial")):
            record = execute_stage(Path("/unused/blender"), "probe", self.root, [], 1, {})
        self.assertTrue(record["timed_out"])
        self.assertIsNone(record["returncode"])
        self.assertEqual((self.root/"probe.stdout.txt").read_text(), "partial")

    def test_fixed_command_flags_and_crash_double(self):
        with patch("lab.runner.subprocess.run", return_value=subprocess.CompletedProcess([], 17, "", "intentional test double")) as run:
            record = execute_stage(Path("/unused/blender"), "probe", self.root, [], 1, {})
        self.assertEqual(record["returncode"], 17)
        command = run.call_args.args[0]
        self.assertIn("--disable-autoexec", command)
        self.assertIn("--factory-startup", command)
        self.assertIn("--python-exit-code", command)
        self.assertNotIn("shell", run.call_args.kwargs)
        self.assertEqual(run.call_args.kwargs["cwd"], self.root)

    def test_invalid_timeout_and_stage(self):
        for timeout in (0, -1, float("nan"), float("inf"), 301, True):
            with self.subTest(timeout=timeout), self.assertRaises(LabError):
                execute_stage(Path("/unused"), "probe", self.root, [], timeout, {})
        with self.assertRaises(LabError):
            execute_stage(Path("/unused"), "arbitrary.py", self.root, [], 1, {})

    def test_result_parser_rejects_false_success(self):
        blend = self.root / "road001.blend"
        blend.write_bytes(b"unit test only; not Blender")
        sha = digest(blend)
        result = {"schema_version": 1, "stage": "verify", "status": "passed", "pid": 123,
                  "blend_path": str(blend), "blend_sha256": sha, "checks": dict.fromkeys(CHECKS, True),
                  "errors": [], "counts": self.fixture["expected_counts"], "max_coordinate_error_m": 0,
                  "vertices": self.fixture["expected_vertices"], "faces": self.fixture["expected_faces"]}
        validate_result(result, "verify", blend, sha, self.fixture)
        for key, value in (("status", "failed"), ("checks", {}), ("checks", []), ("blend_sha256", "0"*64),
                           ("blend_path", str(self.root/"other.blend")), ("pid", True),
                           ("counts", {}), ("errors", ["coordinates"]), ("max_coordinate_error_m", float("nan")),
                           ("max_coordinate_error_m", 1), ("vertices", []), ("faces", [])):
            data = copy.deepcopy(result)
            data[key] = value
            with self.subTest(key=key), self.assertRaises(LabError):
                validate_result(data, "verify", blend, sha, self.fixture)
        with self.assertRaises(LabError):
            validate_result({}, "verify", blend, sha, self.fixture)

    def test_probe_crash_never_becomes_success(self):
        fake = self.root / "fake-binary"
        fake.write_bytes(b"unit test double, never executed")
        with patch("lab.runner.check_executable", return_value=fake), patch("lab.runner.subprocess.run",
                return_value=subprocess.CompletedProcess([], 17, "", "intentional crash double")):
            with self.assertRaises(LabError) as caught:
                run_lab(fake, self.root)
        result = read_json(caught.exception.workspace / "run.json")
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["processes"][0]["returncode"], 17)
        self.assertFalse((caught.exception.workspace / "road001.blend").exists())


if __name__ == "__main__":
    unittest.main()
