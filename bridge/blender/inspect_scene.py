"""Fixed read-only stored-data inspector. No save, evaluated mesh, or arbitrary ops."""

from dataclasses import asdict
import math
import os
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from bridge.contracts import Limits, bounded_hash, bounded_json, encode_report, parse_request
from bridge.geometry import bounds, classify, topology
from lab.contracts import LabError, workspace_file


def inspect(root):
    job = bounded_json(workspace_file(root, "job.json", existing=True), 65536)
    request = parse_request(job["request"])
    limits = Limits(**job["limits"]).validate()
    source = workspace_file(root, "input.blend", existing=True)
    before = bounded_hash(source, limits.input_bytes)
    if before != job["input_sha256"]:
        raise LabError("Blender-side input integrity mismatch")
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    if bpy.context.preferences.filepaths.use_scripts_auto_execute:
        raise LabError("Auto-execution must be disabled")
    if (bpy.data.libraries or bpy.data.movieclips or bpy.data.sounds
            or any(i.source not in ("GENERATED", "VIEWER") for i in bpy.data.images)):
        raise LabError("External libraries/resources are forbidden in approved synthetic fixtures")
    objects = sorted(bpy.data.objects, key=lambda o: o.name)
    meshes = [o.data for o in objects if o.type == "MESH"]
    if (len(objects) > limits.objects or len(bpy.data.collections) > limits.objects*4
            or len(bpy.data.scenes) > limits.objects
            or sum(len(m.vertices) for m in meshes) > limits.vertices
            or sum(len(m.edges) for m in meshes) > limits.vertices*8
            or sum(len(m.polygons) for m in meshes) > limits.faces
            or sum(len(p.vertices) for m in meshes for p in m.polygons) > limits.uv_records
            or sum(len(layer.data) for m in meshes for layer in m.uv_layers) > limits.uv_records):
        raise LabError("Scene exceeds bounded object/geometry/UV limits; no complete result")
    ids = {obj.name: f"object-{index:04d}" for index, obj in enumerate(objects)}
    records = []
    for obj in objects:
        if len(obj.material_slots) > 64 or len(obj.modifiers) > 64:
            raise LabError("Material/modifier metadata limit")
        modifiers = []
        for modifier in obj.modifiers:
            item = {"name": modifier.name, "type": modifier.type, "show_viewport": modifier.show_viewport}
            if modifier.type == "SUBSURF":
                item.update(levels=modifier.levels, render_levels=modifier.render_levels)
            else:
                item["settings_status"] = "unsupported; not evaluated"
            modifiers.append(item)
        record = {"id": ids[obj.name], "name": obj.name, "type": obj.type,
                  "observed": {"location": list(obj.location), "rotation_euler": list(obj.rotation_euler),
                               "scale": list(obj.scale), "matrix_world": [list(row) for row in obj.matrix_world],
                               "hide_viewport": obj.hide_viewport, "hide_render": obj.hide_render,
                               "library_linked": obj.library is not None,
                               "collections": sorted(c.name for c in obj.users_collection),
                               "materials": [s.material.name if s.material else None for s in obj.material_slots],
                               "modifiers": modifiers},
                  "classification": classify(obj.name), "mesh": None,
                  "unavailable": ["evaluated modifiers", "collision behavior", "true road width/camber", "real-world fidelity"]}
        if obj.type == "MESH":
            mesh = obj.data
            mesh.calc_loop_triangles()  # transient derived triangulation only; never saved
            vertices = [list(v.co) for v in mesh.vertices]
            edges = [list(e.vertices) for e in mesh.edges]
            faces = [list(p.vertices) for p in mesh.polygons]
            if any(not math.isfinite(c) for v in vertices for c in v):
                raise LabError("Non-finite coordinate candidate; inspection denied")
            derived = topology(len(vertices), edges, faces)
            derived["counts"]["triangles"] = len(mesh.loop_triangles)
            derived["local_bounds"] = bounds(vertices)
            derived["world_bounds"] = bounds([list(obj.matrix_world @ v.co) for v in mesh.vertices])
            derived["degenerate_face_candidates"] = [p.index for p in mesh.polygons if p.area <= 1e-12]
            derived["missing_material_candidates"] = [p.index for p in mesh.polygons
                if p.material_index >= len(obj.material_slots) or obj.material_slots[p.material_index].material is None]
            record["mesh"] = {"basis": "stored mesh; no evaluated modifiers", "vertices": vertices,
                              "edges": edges, "faces": faces,
                              "normals": [list(p.normal) for p in mesh.polygons],
                              "face_areas": [p.area for p in mesh.polygons],
                              "triangles": [list(t.vertices) for t in mesh.loop_triangles],
                              "material_indices": [p.material_index for p in mesh.polygons],
                              "uv_layers": [{"name": layer.name, "values": [list(loop.uv) for loop in layer.data]}
                                            for layer in mesh.uv_layers], "derived": derived}
        else:
            record["unavailable"].append(f"mesh inspection unsupported for {obj.type}")
        records.append(record)
    collections = {}

    def walk(collection):
        if collection.name in collections:
            return
        collections[collection.name] = {"children": sorted(c.name for c in collection.children),
                                        "objects": sorted(o.name for o in collection.objects)}
        for child in collection.children:
            walk(child)

    for scene in bpy.data.scenes:
        walk(scene.collection)
    scene = bpy.context.scene
    after = bounded_hash(source, limits.input_bytes)
    if before != after:
        raise LabError("Critical: source copy changed")
    return {"schema_version": 1, "status": "complete", "fixture_id": request.fixture_id.value,
            "mode": request.mode.value, "pid": os.getpid(), "source_sha256": before,
            "copy_sha256_after": after, "scene": scene.name, "scenes": sorted(s.name for s in bpy.data.scenes),
            "units": {"system": scene.unit_settings.system, "scale_length": scene.unit_settings.scale_length,
                      "length_unit": scene.unit_settings.length_unit},
            "collections": collections, "objects": records,
            "limits": asdict(limits), "errors": [],
            "interpretation": {"observed": "stored Blender properties/indices/UV values",
                               "derived": "triangulation, topology, bounds, areas, normals; local geometry units",
                               "inferred": "name-based role only", "estimates": "none",
                               "uncertain": "intended function and real-world accuracy unknown"}}


root = Path(sys.argv[sys.argv.index("--")+1])
output = workspace_file(root, "inspection.json")
try:
    result = inspect(root)
    encoded = encode_report(result, result["limits"]["report_bytes"])
except Exception as exc:
    with output.open("xb") as stream:
        stream.write(encode_report({"schema_version": 1, "status": "failed", "errors": [str(exc)]}, 65536))
    raise
with output.open("xb") as stream:
    stream.write(encoded)
