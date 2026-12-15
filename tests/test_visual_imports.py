"""Portable import-only checks. No Blender, product generation or external data."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Run the reviewed visual entries only up to their required job argument.
# No job, input, real bpy, bmesh or add-on is present. Keep all caches local.
BOOT = """
import pathlib,runpy,sys,types
sys.pycache_prefix = str(pathlib.Path.cwd() / 'cache')
sys.dont_write_bytecode = False
sys.modules['bpy'] = types.ModuleType('bpy')
if sys.platform != 'win32':
    sys.modules['resource'] = None
try:
    runpy.run_path(sys.argv[1])
except ValueError as exc:
    if str(exc) != "'--' is not in list":
        raise
else:
    raise AssertionError("missing job boundary")
if 'mutation.blender.common' not in sys.modules:
    raise AssertionError("missing fixed imports")
if 'products.blender.operations' in sys.modules or 'bmesh' in sys.modules:
    raise AssertionError("unexpected product worker dependency")
for name, module in tuple(sys.modules.items()):
    if name.partition('.')[0] in ('lab','bridge','mutation','construction','boundary','geo','products','references'):
        cache = getattr(module,'__cached__',None)
        if cache and pathlib.Path(cache).exists():
            raise AssertionError("fixed module cache: "+name)
"""


class VisualImports(unittest.TestCase):
    def test_fixed_visual_entry_imports(self):
        from references.host import verify_code
        pins = verify_code()
        for module in ("construction", "boundary", "geo", "references"):
            for entry in ("source", "mutate", "corrupt", "inspect"):
                if module == "references" and entry == "source":
                    continue  # ENG-009 delegates source preparation to ENG-008.
                name = f"{module}/blender/{entry}.py"
                with self.subTest(script=name), tempfile.TemporaryDirectory() as tmp:
                    self.assertIn(name, pins)
                    proc = subprocess.run([sys.executable, "-I", "-B", "-S", "-c", BOOT, str(ROOT / name)],
                                          cwd=tmp, stdin=subprocess.DEVNULL, capture_output=True,
                                          timeout=20, text=True)
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    self.assertEqual(proc.stdout, "")

    def test_visual_uv_loops(self):
        from products.uv import directional
        # Three 4 m segments followed by a 3 m segment. Region 1 uses
        # transverse width / 2 and each material change restarts V.
        strip = [(x, y, 0) for x in (0, 4, 8, 12, 15) for y in (3, -3)]
        expected = [(0,0),(1,0),(1,1),(0,1), (0,1),(1,1),(1,2),(0,2),
                    (0,0),(3,0),(3,2),(0,2), (0,0),(1,0),(1,1),(0,1)]
        self.assertEqual(directional(strip, [0,0,1,2]), expected)
        slope = [(x,y,z) for x,z in ((0,0),(3,4)) for y in (3,-3)]
        self.assertEqual(directional(slope,[0]), [(0,0),(1,0),(1,1.25),(0,1.25)])
