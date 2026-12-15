"""Check the entire existing synthetic host chain without starting Blender."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from references.host import verify_code


class HostIntegrity(unittest.TestCase):
    def test_all_engineering_manifests(self):
        pins = verify_code()
        for component in ("mutation", "construction", "boundary", "products", "geo", "references"):
            self.assertIn(component + "/host.py", pins)
        self.assertFalse(any("\\" in name for name in pins))
