"""STAB-04/09 shared probe negative controls, no Blender execution."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab.contracts import LabError
from lab.runner import validate_probe

MANIFEST = json.loads((Path(__file__).parents[1]/"lab/manifest.json").read_bytes())
DATA = dict(blender_version="4.3.2", embedded_python="3.13.5", autoexec_enabled=False,
            build_hash="Unknown", build_date="Unknown", build_time="Unknown",
            platform="Linux", architecture="x86_64", python_executable="/usr/bin/python3")
MARK = "RBA_LAB_PROBE="
LINE = MARK + json.dumps(DATA)


class ProbeAssurance(unittest.TestCase):
    def test_reference(self):
        for sample in (LINE, "Blender 4.3.2\n"+LINE+"\n\nBlender quit\n",
                       LINE+"\nBlender 4.3.2\n\nBlender quit\n"):
            self.assertEqual(validate_probe(sample, MANIFEST), DATA)

    def test_diagnostics(self):
        for msg in ("Traceback (most recent call last):", "WARNING: extra",
                    "ModuleNotFoundError: missing", "Blender 4.1.0", "noise",
                    "Blender quit\nBlender quit", "\x00"):
            with self.subTest(msg=msg), self.assertRaises(LabError):
                validate_probe(msg+"\n"+LINE, MANIFEST)

    def test_duplicate_and_malformed(self):
        for bad in (LINE.replace("{", '{"autoexec_enabled":true,', 1),
                    LINE.replace("{", '{"platform":"Other",', 1),
                    MARK+json.dumps(dict(DATA, extra="unknown")),
                    MARK+json.dumps(dict(DATA, build_hash="other")),
                    MARK+json.dumps(dict(DATA, platform="Windows")),
                    MARK+json.dumps(dict(DATA, python_executable=" ")),
                    MARK+json.dumps(dict(DATA, python_executable="a"*65536)),
                    MARK+"["*1500+"]"*1500, LINE+"\n"+LINE, None, b""):
            with self.subTest(length=len(bad or "")), self.assertRaises(LabError):
                validate_probe(bad, MANIFEST)

    def test_separate_diagnostic_stream(self):
        for stream in ("WARNING: unexpected", "Traceback", " ", None, b""):
            with self.subTest(stream=stream), self.assertRaises(LabError):
                validate_probe(LINE, MANIFEST, stderr=stream)
