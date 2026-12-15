"""STAB-06 bounded preflight oracles. No Blender or workstation inputs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab import windows_profile as profile
from lab.contracts import LabError


class PreflightBounds(unittest.TestCase):
    def test_ambiguous_autoexec_rejected(self):
        line = "RBA_LAB_PROBE=" + json.dumps(dict(profile.EXPECTED, python_executable="python"))
        ambiguous = line.replace('{"', '{"autoexec_enabled":true,"', 1)
        with self.assertRaises(LabError):
            profile.clean_probe(0, ambiguous, "python")

    def test_index_snapshot_survives_replacement(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        index = root / "index"
        raw = b'{"valid":"digest"}'
        index.write_bytes(raw)
        with patch.object(profile, "TREE", hashlib.sha256(raw).hexdigest()):
            snapshot = profile.runtime_index(index)
            index.write_bytes(b'{"other":"changed"}')
            self.assertEqual(snapshot, {"valid": "digest"})
            with self.assertRaises(LabError):
                profile.runtime_index(index)

    def test_real_child_log_bound_and_timeout(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for size, delay, limit, expected in (
            (65536, 0, 5, None), (200000, 10, 5, "excessive"), (0, 10, 0.5, "timeout")
        ):
            with self.subTest(size=size):
                log = root / str(size)
                code = f"import sys,time;sys.stdout.buffer.write(b'x'*{size});sys.stdout.flush();time.sleep({delay})"
                with subprocess.Popen([sys.executable, "-I", "-S", "-c", code], cwd=root,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      stdin=subprocess.DEVNULL) as child:
                    try:
                        if expected:
                            with self.assertRaisesRegex(LabError, expected):
                                profile.capture(child, log, limit)
                        else:
                            self.assertEqual(profile.capture(child, log, limit), 0)
                        self.assertIsNotNone(child.poll())
                        self.assertEqual(log.stat().st_size, min(65536, size))
                    finally:
                        if child.poll() is None:
                            child.kill()
