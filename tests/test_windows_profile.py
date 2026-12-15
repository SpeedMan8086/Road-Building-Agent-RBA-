"""Windows candidate tests. Never start Blender during unit discovery."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.contracts import LabError
from lab.runner import validate_probe


class WindowsProbe(unittest.TestCase):
    def test_zero_exit_traceback_denied(self):
        data = dict(blender_version="5.3.1", embedded_python="3.13.13", platform="Windows",
                    architecture="AMD64", build_hash="6dba84d904e6", build_date="2026-12-08",
                    build_time="02:50:58", python_executable="private", autoexec_enabled=False)
        line = "RBA_LAB_PROBE=" + json.dumps(data)
        dirty = "Traceback (most recent call last):\nModuleNotFoundError: missing\n" + line
        # The original version parser by itself cannot attest clean startup.
        self.assertEqual(validate_probe(dirty, data), data)
        from lab.windows_profile import clean_probe
        self.assertEqual(clean_probe(0, line, "private"), data)
        for code, output in [(0, dirty), (1, line), (0, line + "\n" + line),
                             (0, line.replace("6dba84d904e6", "other")),
                             (0, line.replace("false", "true")), (0, line.replace("private", "elsewhere"))]:
            with self.subTest(code=code, output=output), self.assertRaises(LabError):
                clean_probe(code, output, "private")

    @unittest.skipUnless(os.name == "nt", "Windows Job Object")
    def test_owner_exit_removes_synthetic_child(self):
        import _winapi
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        # Hold an OS handle so process ID reuse cannot masquerade as cleanup.
        code = """
import sys, subprocess
sys.path.insert(0, sys.argv[1])
from lab.windows_profile import join_job
job = join_job()
child = subprocess.Popen([sys.executable, '-I', '-S', '-c', 'import time;time.sleep(15)'],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(child.pid, flush=True)
sys.stdin.readline()
"""
        with subprocess.Popen([sys.executable, "-I", "-B", "-S", "-c", code, str(ROOT)],
                              cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as owner:
            try:
                child = _winapi.OpenProcess(0x100000, False, int(owner.stdout.readline()))
                try:
                    self.assertEqual(_winapi.WaitForSingleObject(child, 0), _winapi.WAIT_TIMEOUT)
                    owner.kill()
                    owner.wait(timeout=5)
                    self.assertEqual(_winapi.WaitForSingleObject(child, 5000), _winapi.WAIT_OBJECT_0)
                finally:
                    _winapi.CloseHandle(child)
            finally:
                if owner.poll() is None:
                    owner.kill()
