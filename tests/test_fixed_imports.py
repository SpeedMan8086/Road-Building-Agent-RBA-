"""Import-only simulation of the embedded interpreter. No Blender, project or extension."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab import windows_inspection as profile

BOOT = """
import pathlib,runpy,sys,types
# Restrict any cache writes in this simulation to the private fixture.
sys.pycache_prefix=str(pathlib.Path.cwd()/'cache')
sys.dont_write_bytecode=False
sys.modules['bpy']=types.ModuleType('bpy')
try:
    runpy.run_path(sys.argv[1])
except ValueError as exc:
    if str(exc)!="'--' is not in list": raise
else:
    raise AssertionError("did not stop before job access")
if 'bridge.contracts' not in sys.modules:raise AssertionError("no fixture import")
"""


class FixedTree(unittest.TestCase):
    def test_no_bytecode_on_first_import(self):
        table = {**profile.pins(), **{"lab/"+k:v for k,v in profile.native.INPUTS.items()}}
        for script in sorted(set(profile.SCRIPTS.values())):
            with self.subTest(script=script), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                fixed = root / "fixed"
                for name, sha in table.items():
                    dest = fixed / name
                    dest.parent.mkdir(exist_ok=True, parents=True)
                    src = ROOT / name
                    profile.win.copy_verified(src, dest, src.stat().st_size, sha)
                subprocess.run([sys.executable, "-I", "-B", "-S", "-c", BOOT, str(fixed / script)],
                               cwd=root, check=True, stdin=subprocess.DEVNULL, timeout=15)
                self.assertEqual(profile.native.inventory(fixed), table)
                caches = [p.name for p in (root / "cache").rglob("*.pyc") if "fixed" in p.parts]
                self.assertEqual(caches, [])
