"""Independent synthetic oracles for decoded DEM5A records. No geographic payload."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge.contracts import LabError
from references.dem5a import decode, seam, assess_controls


def example(**changes):
    # Synthetic angular bounds in integer tenths of an arcsecond, not a real tile.
    data = dict(crs="JGD2024", axes="B,L", vertical="SYNTHETIC-HEIGHT",
                bounds=(0,0,300,450), low=(0,0), high=(224,149),
                step=(2,2), alignment="center", order="+x -y", start=(224,0),
                values=[("地表面","1.25"),("データなし","-9999."),("地表面","-0.5")])
    return dict(data, **changes)


class PilotMetadata(unittest.TestCase):
    def test_scan_and_omission(self):
        grid=decode(example())
        self.assertEqual(grid.cell(224,0), ((299,449),1.25))
        self.assertEqual(grid.cell(0,1), ((297,1),None))
        self.assertEqual(grid.cell(1,1), ((297,3),-0.5))
        self.assertEqual(grid.cell(0,0), ((299,1),None))
        self.assertEqual(grid.cell(224,149), ((1,449),None))
        for xy in [(-1,0),(225,0),(0,150),(True,0)]:
            with self.assertRaises(LabError):grid.cell(*xy)

    def test_profile_refusals(self):
        for change in (dict(crs="WGS84"),dict(axes="L,B"),dict(vertical="ellipsoidal"),
                       dict(bounds=(0,0,450,300)),dict(low=(1,0)),dict(high=(225,150)),
                       dict(step=(1,2)),dict(alignment="corner"),dict(order="+x +y"),
                       dict(start=(224,149)),dict(start=(0,-1)),dict(extra=True),
                       dict(values=[]),dict(values=[("地表面","nan")]),
                       dict(values=[("地表面","-9999.")]),dict(values=[("海水面","0")]),
                       dict(values=[("データなし","0")]),dict(values=[("地表面","inf")])):
            with self.subTest(change=change),self.assertRaises(LabError):decode(example(**change))

    def test_seam(self):
        left=decode(example())
        right=decode(example(bounds=(0,450,300,900),start=(0,0)))
        self.assertEqual(seam(left,right,0), (1.25,1.25))
        with self.assertRaises(LabError):seam(left,right,1)
        with self.assertRaises(LabError):seam(right,left,0)
        with self.assertRaises(LabError):seam(left,left,0)

    def test_independent_controls(self):
        # Fixture thresholds only. No real survey tolerances implied.
        anchors=[("a",0,0),("b",10,0),("c",0,10)]
        checks=[("p",3,2,0.03,0.04,0.02),("q",2,4,0.,0.,0.01)]
        result=assess_controls(anchors,checks,0.06,0.03)
        self.assertAlmostEqual(result["max_xy"],0.05)
        self.assertAlmostEqual(result["rmse_z"],math.sqrt(0.00025))
        for a,c,h,v in [(anchors[:2],checks,.1,.1),(anchors,checks[:1],.1,.1),
                        (anchors,checks,.04,.1),(anchors,checks,.1,.01),
                        (anchors,checks,.1,float("nan")),(anchors,checks*2,.1,.1),
                        (anchors[:2]+[("c",20,0)],checks,.1,.1),
                        (anchors,checks+[("a",2,3,0.,0.,0.)],.1,.1),
                        (anchors,checks+[("new",0,0,0.,0.,0.)],.1,.1)]:
            with self.assertRaises(LabError):assess_controls(a,c,h,v)
