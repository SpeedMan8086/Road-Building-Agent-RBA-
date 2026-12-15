"""PM-05. Offline process doubles. Never run the composite generator or Blender."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bridge.contracts import LabError
from lab.runner import validate_probe
from lab.windows_profile import clean_probe, EXPECTED
from mutation import host
from boundary import host as boundary
from construction import host as construction
from products import host as products
from geo import host as geo
from references import host as references

# Verbatim wrapper status from review 6349472741. The private process.json
# (321b67204c62040dabcf348f8ea2e6d3ae86e98e0b3d62a4514905561af2deb0)
# remains in Cloud. Reconstruct the rest from the recorded real Cloud identity.
STATUS = "ENG004_CONTAINMENT=seccomp_network_and_group_denial,rlimit_fsize_cpu_as_core\n"
IDENTITY = json.loads((ROOT / "reports/ENG-005_QUALIFICATION.json").read_bytes())["environment"]
LINE = "RBA_LAB_PROBE=" + json.dumps(IDENTITY, sort_keys=True) + "\n"
DIRECT = LINE + "Blender 4.3.2\n\nBlender quit\n"
MANIFEST = json.loads((ROOT / "lab/manifest.json").read_bytes())


class ProbeWritten(Exception):
    pass


class ContainedProbe(unittest.TestCase):
    def prepare_probe(self, module, stdout, stderr="", rc=0, failure=None):
        def stage(folder, kind, *args, **kwargs):
            self.assertEqual(kind, "probe")
            return dict(stdout=stdout, stderr=stderr, returncode=rc, failure=failure)

        def capture(path, data):
            self.assertEqual(path.name, "blender.json")
            self.assertEqual(data, IDENTITY)
            raise ProbeWritten()

        writer = geo if module is references else module
        with tempfile.TemporaryDirectory() as tmp, patch.object(host, "stage", stage), \
                patch.object(writer, "write", capture), patch("subprocess.Popen", side_effect=AssertionError):
            module.prepare(Path(tmp))

    def test_reviewed_marker_through_each_preparation(self):
        for module in (host, construction, boundary, products, geo, references):
            with self.subTest(module=module.__name__), self.assertRaises(ProbeWritten):
                self.prepare_probe(module, STATUS + DIRECT)

    def test_missing_marker_denied_in_every_contained_preparation(self):
        for module in (host, construction, boundary, products, geo, references):
            with self.subTest(module=module.__name__), self.assertRaises(LabError):
                self.prepare_probe(module, DIRECT)

    def test_marker_order_and_diagnostics(self):
        msg = STATUS + DIRECT
        for out in (STATUS, "\n"+msg, STATUS+msg, DIRECT+STATUS, LINE+STATUS+"Blender 4.3.2\n",
                    STATUS.replace("core", "core ")+DIRECT, STATUS.lower()+DIRECT,
                    STATUS+"warning\n"+DIRECT, msg+"noise\n", msg+"Traceback\n", msg+LINE,
                    msg.replace("4.3.2", "4.3.1"), msg.replace("false", "true"),
                    msg.replace("Linux", "Windows"), msg+"\n"*(65537-len(msg)), None):
            with self.subTest(prefix=str(out)[:24]), self.assertRaises(LabError):
                self.prepare_probe(host, out)
        for kwargs in (dict(stderr="warning"), dict(stderr=STATUS), dict(stderr=None),
                       dict(rc=17), dict(rc=False), dict(failure="timeout")):
            with self.subTest(kwargs=kwargs), self.assertRaises(LabError):
                self.prepare_probe(host, msg, **kwargs)

    def test_no_direct_or_windows_exception(self):
        self.assertEqual(validate_probe(DIRECT, MANIFEST), IDENTITY)
        with self.assertRaises(LabError):
            validate_probe(STATUS+DIRECT, MANIFEST)
        windows = "RBA_LAB_PROBE="+json.dumps(dict(EXPECTED, python_executable="private"))
        clean_probe(0, windows, "private")
        with self.assertRaises(LabError):
            clean_probe(0, STATUS+windows, "private")
