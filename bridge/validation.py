"""Strict result validation plus independent synthetic acceptance oracles."""

import math
from bridge.contracts import LabError, finite_tree
from bridge.geometry import bounds, classify, topology


def close(actual, expected, tolerance=1e-5):
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        return type(actual) in (int, float) and math.isfinite(actual) and abs(actual-expected) <= tolerance
    if isinstance(expected, list):
        return isinstance(actual, list) and len(actual)==len(expected) and all(close(a,b,tolerance) for a,b in zip(actual,expected))
    if isinstance(expected, dict):
        return isinstance(actual, dict) and set(actual)==set(expected) and all(close(actual[k],v,tolerance) for k,v in expected.items())
    return actual == expected


def validate_result(data, request, expected_hash, limits):
    from dataclasses import asdict
    from bridge.contracts import request_dict
    requested = request_dict(request)
    try:
        finite_tree(data)
        required = {"schema_version", "status", "fixture_id", "mode", "pid", "source_sha256", "copy_sha256_after",
                    "scene", "scenes", "units", "collections", "objects", "limits", "errors", "interpretation"}
        if (type(data) is not dict or set(data) != required or type(data["schema_version"]) is not int
                or data["schema_version"] != 1 or data["status"] != "complete" or data["errors"] != []
                or data["fixture_id"] != requested["fixture_id"] or data["mode"] != requested["mode"]
                or data["source_sha256"] != expected_hash or data["copy_sha256_after"] != expected_hash
                or data["limits"] != asdict(limits) or type(data["pid"]) is not int or data["pid"] <= 0):
            raise LabError("Invalid/contradictory inspection envelope")
        objects = data["objects"]
        if (data["scene"] not in data["scenes"] or set(data["units"])!={"system","scale_length","length_unit"}
                or type(data["units"]["scale_length"]) not in (int,float) or data["units"]["scale_length"]<=0
                or set(data["interpretation"])!={"observed","derived","inferred","estimates","uncertain"}
                or not all(isinstance(v,str) and v for v in data["interpretation"].values())):
            raise LabError("Invalid scene/units/interpretation metadata")
        if type(objects) is not list or len(objects)>limits.objects or len(data["collections"])>limits.objects*4:
            raise LabError("Object/collection result bounds")
        names, identifiers, nvertices, nfaces, nuvs = set(), set(), 0, 0, 0
        for obj in objects:
            if set(obj)!={"id","name","type","observed","classification","mesh","unavailable"}:
                raise LabError("Invalid object fields")
            if obj["name"] in names or obj["id"] in identifiers:
                raise LabError("Duplicate snapshot identity")
            names.add(obj["name"])
            identifiers.add(obj["id"])
            if obj["classification"] != classify(obj["name"]):
                raise LabError("Classification falsely claims verified function")
            observed = obj["observed"]
            if set(observed)!={"location","rotation_euler","scale","matrix_world","hide_viewport","hide_render","library_linked","collections","materials","modifiers"}:
                raise LabError("Invalid observed object fields")
            if (any(type(observed[k]) is not bool for k in ("hide_viewport","hide_render","library_linked"))
                    or any(c not in data["collections"] for c in observed["collections"])
                    or any(m is not None and not isinstance(m,str) for m in observed["materials"])):
                raise LabError("Invalid object visibility/linkage/material metadata")
            for key, length in (("location",3),("rotation_euler",3),("scale",3)):
                if len(observed[key])!=length or not all(type(v) in (int,float) for v in observed[key]):
                    raise LabError("Invalid transform")
            matrix = observed["matrix_world"]
            if len(matrix)!=4 or any(len(row)!=4 or any(type(v) not in (int,float) for v in row) for row in matrix):
                raise LabError("Invalid world matrix")
            mesh = obj["mesh"]
            if obj["type"] != "MESH":
                if mesh is not None or not obj["unavailable"]:
                    raise LabError("Unsupported object falsely reported as mesh")
                continue
            if (set(mesh)!={"basis","vertices","edges","faces","normals","face_areas","triangles","material_indices","uv_layers","derived"}
                    or mesh["basis"]!="stored mesh; no evaluated modifiers"):
                raise LabError("Invalid stored mesh schema")
            vertices, edges, faces = mesh["vertices"], mesh["edges"], mesh["faces"]
            nvertices += len(vertices)
            nfaces += len(faces)
            if nvertices>limits.vertices or nfaces>limits.faces or len(edges)>limits.vertices*8:
                raise LabError("Geometry result bounds")
            if any(len(v)!=3 or any(type(c) not in (int,float) for c in v) for v in vertices):
                raise LabError("Invalid vertex coordinates")
            if any(len(e)!=2 for e in edges) or any(len(f)<3 for f in faces):
                raise LabError("Invalid topology records")
            if any(type(i) is not int or not 0<=i<len(vertices) for row in edges+faces for i in row):
                raise LabError("Out-of-range geometry indices")
            expected = topology(len(vertices), edges, faces)
            expected["counts"]["triangles"] = len(mesh["triangles"])
            expected["face_size_histogram"] = {str(k):v for k,v in expected["face_size_histogram"].items()}
            for key, value in expected.items():
                # JSON normalizes tuples to lists.
                import json
                if mesh["derived"][key] != json.loads(json.dumps(value)):
                    raise LabError(f"Contradictory derived metric: {key}")
            world = [[sum(matrix[i][j]*v[j] for j in range(3))+matrix[i][3] for i in range(3)] for v in vertices]
            if not close(mesh["derived"]["local_bounds"], bounds(vertices)) or not close(mesh["derived"]["world_bounds"], bounds(world)):
                raise LabError("Contradictory coordinate bounds")
            if (len(mesh["normals"])!=len(faces) or any(len(n)!=3 or any(type(v) not in (int,float) for v in n) for n in mesh["normals"])
                    or len(mesh["face_areas"])!=len(faces) or any(a<0 for a in mesh["face_areas"])
                    or len(mesh["material_indices"])!=len(faces)
                    or any(type(i) is not int or i<0 for i in mesh["material_indices"])):
                raise LabError("Invalid face measurements/material records")
            if (len(mesh["triangles"]) != sum(len(f)-2 for f in faces)
                    or any(len(t)!=3 or any(type(i) is not int or not 0<=i<len(vertices) for i in t) for t in mesh["triangles"])):
                raise LabError("Invalid triangulation records")
            if mesh["derived"]["degenerate_face_candidates"] != [i for i,a in enumerate(mesh["face_areas"]) if a<=1e-12]:
                raise LabError("Contradictory degenerate candidates")
            for uv in mesh["uv_layers"]:
                nuvs += len(uv["values"])
                if len(uv["values"])!=sum(map(len,faces)) or any(len(v)!=2 or any(type(c) not in (int,float) for c in v) for v in uv["values"]):
                    raise LabError("Invalid per-loop UV records")
            if nuvs>limits.uv_records:
                raise LabError("UV result bounds")
        for collection in data["collections"].values():
            if not set(collection["objects"]) <= names or not set(collection["children"]) <= set(data["collections"]):
                raise LabError("Invalid collection references")
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        raise LabError("Malformed inspection result") from exc
    return data


def qualify_expected(result, road_spec, scene_spec):
    """Oracle specifications predate inspection execution and are not creator logs."""
    objects = {o["name"]: o for o in result["objects"]}
    if result["fixture_id"] == "road001":
        if set(objects) != {"RBA_LAB_Road_001"}:
            raise LabError("Road fixture object mismatch")
        obj = objects["RBA_LAB_Road_001"]
        mesh = obj["mesh"]
        expected_counts = {"vertices":22,"edges":31,"faces":10,"triangles":20,"boundary_edges":22,
                           "interior_edges":9,"nonmanifold_edges":0,"loose_vertices":0,"loose_edges":0,"components":1}
        if (mesh["derived"]["counts"]!=expected_counts or mesh["faces"]!=road_spec["expected_faces"]
                or not close(mesh["vertices"],road_spec["expected_vertices"])
                or not close(obj["observed"]["matrix_world"], [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]])
                or any(n[2]<=0 for n in mesh["normals"]) or any(a<=0 for a in mesh["face_areas"])):
            raise LabError("Independent Road Test 001 expectations failed")
    else:
        if result["scene"]!=scene_spec["scene"] or result["collections"]!=scene_spec["collections"] or set(objects)!=set(scene_spec["objects"]):
            raise LabError("Independent scene/collection inventory failed")
        for name, expected in scene_spec["objects"].items():
            obj, mesh = objects[name], objects[name]["mesh"]
            if obj["type"]!=expected["type"] or obj["classification"]["role"]!=expected["classification"]:
                raise LabError(f"Object classification mismatch: {name}")
            for key, value in expected.items():
                if key in ("type", "classification"):
                    continue
                if key in ("location","rotation_euler","scale","materials","modifiers"):
                    actual = obj["observed"][key]
                elif key == "mesh":
                    actual = mesh
                elif key in ("counts","world_bounds","nonmanifold_pairs","loose_vertex_indices","loose_edge_pairs","boundary_branches"):
                    actual = mesh["derived"][key]
                else:
                    actual = mesh[key]
                if not close(actual,value):
                    raise LabError(f"Independent expectation failed: {name}/{key}")
    if result["units"] != {"system":"METRIC", "scale_length":1.0, "length_unit":"METERS"}:
        raise LabError("Fixture units mismatch")
    return True
