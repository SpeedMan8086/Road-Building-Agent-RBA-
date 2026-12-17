"""Disposable loops. Straight surrogate for 003 tests region math only."""
import copy
import math
import unittest

from bridge.contracts import LabError
from lab.visual_loops import check, NAMES
from products.uv import directional


def inputs():
    a = [[x, y, 0] for x in (0, 4, 8) for y in (3, -3)]
    b = [[x, y, 2] for y in (20, 23, 26) for x in (8, 12)]
    c = [[x, y, 0] for x in range(26) for y in (3, -3)]
    d = [[x, y, z] for x, z in ((0, 0), (4, 0), (9, .5)) for y in (3, -3)]
    locked = dict(zip(NAMES, [a, b, c, d, d[:4], d[2:]]))
    rows = [[0, 0], [1, 1], [0]*8+[1]*8+[2]*9, [0, 1], [0], [1]]
    materials = ["RoadWhiteLines", "RoadNoLines", "RoadWhiteLinesCracked"]
    roads = {}
    for name, ids in zip(NAMES, rows):
        vertices = copy.deepcopy(locked[name])
        slots = sorted(set(ids))
        roads[name] = dict(v=vertices, f=[[i,i+1,i+3,i+2] for i in range(0,len(vertices)-2,2)],
                           slots=[materials[i] for i in slots], indices=[slots.index(i) for i in ids],
                           uv={"RoadUV": list(map(list, directional(vertices, ids)))})
    return roads, locked


class Loops(unittest.TestCase):
    def test_regions(self):
        roads, locked = inputs()
        self.assertEqual(max(check(roads, locked).values()), 0)
        self.assertEqual(roads[NAMES[1]]["uv"]["RoadUV"][2], [2, 1.5])

    def test_bad_records(self):
        for path, value in [(("indices", 0), False), (("f", 0, 1), True),
                            (("uv","RoadUV",1,0), True), (("uv","RoadUV",1,0), math.nan),
                            (("uv","RoadUV",1,0), -1), (("slots",0), "Other"),
                            (("v",0,0), 1), (("v",0,0), 10**400)]:
            with self.subTest(path=path, value=value):
                roads, locked = inputs()
                target = roads[NAMES[0]]
                for field in path[:-1]:
                    target = target[field]
                target[path[-1]] = value
                with self.assertRaises(LabError):
                    check(roads, locked)

    def test_seams_and_scope(self):
        for index in (4, 5):
            roads, locked = inputs()
            roads[NAMES[index]]["uv"]["RoadUV"][1][0] += 1e-6
            with self.assertRaises(LabError):
                check(roads, locked)
        roads, locked = inputs()
        with self.assertRaises(LabError):
            check(roads | {"Other": {}}, locked)

    def test_translated_fixed_source(self):
        for index in (0, 1, 3):
            roads, locked = inputs()
            name = NAMES[index]
            for v in roads[name]["v"]:
                v[0] += 1
            locked[name] = copy.deepcopy(roads[name]["v"])
            with self.assertRaises(LabError):
                check(roads, locked)

    def test_same_material_loop_gap(self):
        for previous, current in ((2, 5), (3, 4)):
            for axis in (0, 1):
                with self.subTest(previous=previous, axis=axis):
                    roads, locked = inputs()
                    loops = roads[NAMES[0]]["uv"]["RoadUV"]
                    loops[previous][axis] += 9e-6
                    loops[current][axis] -= 9e-6
                    with self.assertRaises(LabError):
                        check(roads, locked)
