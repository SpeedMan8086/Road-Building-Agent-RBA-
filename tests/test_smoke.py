"""Verify the Python test workflow without RBA or Blender dependencies."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class WorkflowSmokeTest(unittest.TestCase):
    def test_utf8_file_round_trip(self):
        """Exercise standard-library imports and portable filesystem access."""
        payload = {"project": "RBA", "message": "Workflow smoke check \u2713"}
        with TemporaryDirectory() as directory:
            path = Path(directory) / "smoke.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), payload)


if __name__ == "__main__":
    unittest.main()
