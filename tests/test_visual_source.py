"""Offline fixed visual-source oracles. Synthetic records only, no Blender."""
from copy import deepcopy
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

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


def fixture(module, windows=False):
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
    sentinel["properties"].update(hide_render=False, hide_viewport=False, visible_camera=True,
                                  visible_diffuse=True, visible_glossy=True, visible_shadow=True,
                                  visible_transmission=True, visible_volume_scatter=True)
    if sentinel["modifiers"]:
        sentinel["modifiers"][0]["properties"].update(
            show_render=True, render_levels=2, subdivision_type="CATMULL_CLARK",
            boundary_smooth="ALL", uv_smooth="PRESERVE_BOUNDARIES", use_creases=True,
            use_custom_normals=False, use_limit_surface=True, quality=3)
        if windows:
            sentinel["modifiers"][0]["properties"]["use_adaptive_subdivision"] = False
    color = [0.800000011920929]*3+[1.]
    mat = dict(name="Sentinel_Material", custom={}, nodes=None,
               properties=dict(diffuse_color=color, metallic=0., roughness=0.4000000059604645,
                               specular_intensity=0.5, specular_color=[1.,1.,1.],
                               use_backface_culling=False, use_nodes=windows))
    if windows:
        sockets = {"Base Color": color[:], "Metallic": 0., "Roughness": .5, "Alpha": 1.,
                   "IOR": 1.5, "Specular IOR Level": .5, "Emission Strength": 0.,
                   "Transmission Weight": 0., "Coat Weight": 0., "Sheen Weight": 0.,
                   "Subsurface Weight": 0., "Normal": [0.,0.,0.]}
        mat["nodes"] = dict(nodes=[
            dict(name="Principled BSDF", type="ShaderNodeBsdfPrincipled", properties=dict(mute=False),
                 inputs=[dict(name=k, default_value=v) for k,v in sockets.items()]),
            dict(name="Material Output", type="ShaderNodeOutputMaterial",
                 properties=dict(mute=False, is_active_output=True, target="ALL"), inputs=[])],
            links=[["Principled BSDF","BSDF","Material Output","Surface"]])
    return dict(objects=objects, materials=[mat],
                scenes=[dict(objects=[o["name"] for o in objects],
                             units=dict(system="METRIC", scale_length=1., length_unit="METERS"))])


def replay_source(module, source):
    """Offline replay for the measured source, before any registration. Never mutate the input."""
    windows = construction.sys.platform == "win32"
    if module.qualify_source(source)["status"] != "passed":
        raise AssertionError("positive source denied")
    cases = [("material","diffuse_color",[1.,0.,0.,1.]), ("material","metallic",1.),
             ("material","roughness",0.), ("material","specular_intensity",0.),
             ("material","use_nodes",not windows), ("material","use_backface_culling",True),
             ("object","hide_render",True), ("object","hide_viewport",True),
             ("object","visible_camera",False), ("object","visible_shadow",False)]
    if module in (construction,boundary):
        cases.extend([("modifier","render_levels",5), ("modifier","show_render",False),
                      ("modifier","subdivision_type","SIMPLE"), ("modifier","quality",1),
                      ("modifier","uv_smooth","NONE"), ("modifier","use_creases",False),
                      ("modifier","use_limit_surface",False), ("modifier","use_custom_normals",True),
                      ("modifier","boundary_smooth","PRESERVE_CORNERS")])
        if windows:
            cases.append(("modifier","use_adaptive_subdivision",True))
    if windows:
        cases.extend([("shader","default_value",[1.,0.,0.,1.]), ("graph","links",[])])
    for kind, field, value in cases:
        bad = deepcopy(source)
        mat = next(m for m in bad["materials"] if m["name"] == "Sentinel_Material")
        obj = next(o for o in bad["objects"] if o["name"] == "Protected_Sentinel")
        if kind == "object": target = obj["properties"]
        elif kind == "material": target = mat["properties"]
        elif kind == "modifier": target = obj["modifiers"][0]["properties"]
        elif kind == "shader": target = next(v for node in mat["nodes"]["nodes"] for v in node["inputs"] if v["name"] == "Base Color")
        else: target = mat["nodes"]
        target[field] = value
        try:
            module.qualify_source(bad)
        except LabError:
            continue
        raise AssertionError((module.__name__, kind, field, "accepted"))
    return len(cases)


class VisualSource(unittest.TestCase):
    def test_pm_26_01(self):
        for module in (construction, boundary, geo, references):
            for windows in (False, True):
                platform = "win32" if windows else "linux"
                with patch.object(construction, "sys", SimpleNamespace(platform=platform)):
                    source = fixture(module, windows)
                    count = replay_source(module, source)
                    self.assertEqual(count, 10 + 2*windows + (9+windows)*(module in (construction,boundary)))

    def test_initial_sentinel(self):
        for module in (construction, boundary, geo, references):
            source = fixture(module, sys.platform == "win32")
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
