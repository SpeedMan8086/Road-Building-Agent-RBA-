"""Offline fixed visual-source oracles. Synthetic records only, no Blender."""
from copy import deepcopy
import unittest

from bridge.contracts import LabError
from bridge.geometry import topology
from construction import validation as construction
from boundary import validation as boundary
from boundary.fixtures.oracle import frame, reference
from geo import validation as geo
from geo.plans import GUARD, ALIAS
from references import validation as references


def strip(name, coords):
    faces = [[i, i+1, i+3, i+2] for i in range(0, len(coords)-2, 2)]
    edges = sorted({tuple(sorted((a, b))) for f in faces for a, b in zip(f, f[1:]+f[:1])})
    mesh = dict(vertices=[dict(co=p) for p in coords], faces=[dict(indices=f) for f in faces],
                edges=[dict(indices=list(e)) for e in edges])
    # Minimal unrelated strip summaries for the existing topology checks.
    derived = dict(topology=topology(len(coords), edges, faces), triangles=[[]]*2*len(faces),
                   face_normals=[[0, 0, 1]]*len(faces), triangle_normals=[[0, 0, 1]]*2*len(faces),
                   face_areas=[1]*len(faces), triangle_areas=[0.5]*2*len(faces))
    return dict(name=name, mesh=mesh, derived=derived)


def fixture(module):
    sentinel = dict(name="Protected_Sentinel", properties=dict(location=[300, 300, 5]),
                    world_matrix=[[1,0,0,300],[0,1,0,300],[0,0,1,5],[0,0,0,1]],
                    custom={"rtp_protected": "ENG005 synthetic sentinel"},
                    materials=["Sentinel_Material"], modifiers=[],
                    mesh=dict(name="Protected_Sentinel_Mesh",
                              vertices=[dict(co=p) for p in [[0,0,0],[2,0,0],[2,2,0],[0,2,0]]],
                              edges=[dict(indices=e) for e in [[0,1],[1,2],[2,3],[3,0]]],
                              faces=[dict(indices=[0,1,2,3], properties=dict(material_index=0))],
                              uv=[dict(name="Sentinel_UV", values=[[0,0],[1,0],[1,1],[0,1]])]))
    objects = [sentinel]
    if module in (geo, references):
        # Existing read-only alias inventory represented only as validator inputs.
        for name in (GUARD, ALIAS):
            objects.append(dict(name=name, mesh=dict(vertices=[dict(co=p) for p in [[0,0,0],[1,0,0],[0,0,1]]])))
    else:
        sentinel["modifiers"] = [dict(name="Sentinel_Subdivision", type="SUBSURF",
                                     properties=dict(levels=1, show_viewport=False))]
        seam = [[-4,3,0],[-4,-3,0],[0,3,0],[0,-3,0]]
        if module is boundary:
            pair = [reference("d", 0, side) for side in ("left", "right")]
            t = frame("d", 0)[2]
            seam = [[x-4*t[0], y-4*t[1], z] for x,y,z in pair] + pair
            for name in ("Axis_H", "Axis_V"):
                pts = [reference("b", s, side) for s in (0,10,20,40) for side in ("left","right")]
                for p in pts[2:6]:
                    if name == "Axis_H":
                        p[0] += .2
                        p[1] += .1
                    else:
                        p[2] += .2
                objects.append(strip(name, pts))
        objects.append(strip("Protected_Road", seam))
        for suffix in ("H", "L", "V", "Sharp"):
            horizontal = suffix in ("H", "L")
            ys = [0,3,0,0] if horizontal else [0]*4
            zs = [0,.2,.7,1] if horizontal else [0,1,.7,2]
            coords = [[x,y+dy,z] for x,y,z in zip([0,2,5,9],ys,zs) for dy in (.5,-.5)]
            objects.append(strip("Interpolation_"+suffix, coords))
    return dict(objects=objects, materials=[dict(name="Sentinel_Material")],
                scenes=[dict(objects=[o["name"] for o in objects],
                             units=dict(system="METRIC", scale_length=1., length_unit="METERS"))])


class VisualSource(unittest.TestCase):
    def test_initial_sentinel(self):
        for module in (construction, boundary, geo, references):
            source = fixture(module)
            self.assertEqual(module.qualify_source(source)["status"], "passed")
            for case in ("slot", "material", "uv", "layer", "corner", "face", "edge", "location",
                         "world", "marker", "modifier", "duplicate", "unlinked", "missing",
                         "slot_index", "extra_layer", "layer_name", "mesh_name", "bool_coord",
                         "short_uv", "scene_type", "extra_scene", "missing_face", "duplicate_material"):
                bad = deepcopy(source)
                obj = bad["objects"][0]
                mesh = obj["mesh"]
                if case == "slot": obj["materials"] = []
                if case == "material": bad["materials"] = []
                if case == "uv": mesh["uv"][0]["values"][1][0] = .75
                if case == "layer": mesh["uv"].clear()
                if case == "corner": mesh["vertices"][0]["co"][2] = .25
                if case == "face": mesh["faces"][0]["indices"].reverse()
                if case == "edge": mesh["edges"][0]["indices"] = [0,2]
                if case == "location": obj["properties"]["location"][2] = 6
                if case == "world": obj["world_matrix"][0][3] = 0
                if case == "marker": obj["custom"].clear()
                if case == "modifier": obj["modifiers"] = [dict(name="Unexpected")]
                if case == "duplicate": bad["objects"].append(deepcopy(obj))
                if case == "unlinked": bad["scenes"][0]["objects"].remove(obj["name"])
                if case == "missing": del mesh["uv"]
                if case == "slot_index": mesh["faces"][0]["properties"]["material_index"] = 1
                if case == "extra_layer": mesh["uv"].append(deepcopy(mesh["uv"][0]))
                if case == "layer_name": mesh["uv"][0]["name"] = "WrongUV"
                if case == "mesh_name": mesh["name"] = "WrongMesh"
                if case == "bool_coord": mesh["vertices"][0]["co"][0] = False
                if case == "short_uv": mesh["uv"][0]["values"].pop()
                if case == "scene_type": bad["scenes"][0]["objects"] = obj["name"]
                if case == "extra_scene": bad["scenes"].append(deepcopy(bad["scenes"][0]))
                if case == "missing_face": mesh["faces"].clear()
                if case == "duplicate_material": bad["materials"] *= 2
                with self.subTest(module=module.__name__, case=case), self.assertRaises(LabError):
                    module.qualify_source(bad)
