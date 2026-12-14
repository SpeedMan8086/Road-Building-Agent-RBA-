"""Independent persisted-mesh inspection: no creator code or creation log reads."""

from collections import Counter
import math
from pathlib import Path
import os
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.contracts import digest, load_fixture, workspace_file, write_json
from lab.visuals import write_wireframes


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 3:
        raise ValueError("Expected workspace, pinned fixture hash, generated blend hash")
    root, fixture_hash, expected_blend_hash = Path(args[0]), args[1], args[2]
    fixture = load_fixture(workspace_file(root, "fixture.json", existing=True), fixture_hash)
    blend = workspace_file(root, "road001.blend", existing=True)
    result_path = workspace_file(root, "verify.json")
    if digest(blend) != expected_blend_hash:
        raise ValueError("Persisted artifact hash mismatch before open")
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False, use_scripts=False)
    if bpy.context.preferences.filepaths.use_scripts_auto_execute:
        raise ValueError("Auto-execution enabled")
    objects = list(bpy.context.scene.objects)
    if len(objects) != 1 or objects[0].type != "MESH" or objects[0].name != fixture["object_name"]:
        raise ValueError("Expected exactly the synthetic road mesh object")
    obj = objects[0]
    mesh = obj.data
    mesh.calc_loop_triangles()
    vertices = [list(v.co) for v in mesh.vertices]
    faces = [list(p.vertices) for p in mesh.polygons]
    edges = [tuple(sorted(e.vertices)) for e in mesh.edges]
    expected_edges = set()
    for face in fixture["expected_faces"]:
        expected_edges.update(tuple(sorted((a, b))) for a, b in zip(face, face[1:]+face[:1]))
    incidence = Counter()
    for polygon in mesh.polygons:
        incidence.update(tuple(sorted(edge)) for edge in polygon.edge_keys)
    neighbors = {i: set() for i in range(len(vertices))}
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    remaining = set(neighbors)
    components = 0
    while remaining:
        components += 1
        pending = [remaining.pop()]
        while pending:
            for neighbor in neighbors[pending.pop()]:
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    pending.append(neighbor)
    counts = dict(vertices=len(vertices), edges=len(edges), quads=sum(len(f)==4 for f in faces),
                  loop_triangles=len(mesh.loop_triangles), boundary_edges=sum(incidence[e]==1 for e in edges),
                  interior_edges=sum(incidence[e]==2 for e in edges), connected_components=components,
                  loose_vertices=sum(not v for v in neighbors.values()), loose_edges=sum(incidence[e]==0 for e in edges))
    coordinate_errors = [math.dist(actual, expected) for actual, expected
                         in zip(vertices, fixture["expected_vertices"])]
    finite = all(math.isfinite(c) for v in vertices for c in v)
    max_error = max(coordinate_errors, default=0) if finite else None
    normals = [list(p.normal) for p in mesh.polygons]
    areas = [p.area for p in mesh.polygons]
    triangle_normals = [list(t.normal) for t in mesh.loop_triangles]
    triangle_areas = [t.area for t in mesh.loop_triangles]
    identity = [[float(i == j) for j in range(4)] for i in range(4)]
    checks = {
        "counts": counts == fixture["expected_counts"] and len(faces) == 10,
        "coordinates": finite and len(vertices)==22 and max_error <= fixture["coordinate_tolerance_m"],
        "face_indices_winding": faces == fixture["expected_faces"],
        "edge_incidence": set(edges)==expected_edges and len(edges)==len(set(edges)) and all(n in (1,2) for n in incidence.values()),
        "connectivity": components==1 and counts["loose_vertices"]==0 and counts["loose_edges"]==0,
        "normals": len(normals)==10 and all(all(math.isfinite(v) for v in n) and n[2]>0 for n in normals),
        "areas": len(areas)==10 and all(math.isfinite(a) and a>0 for a in areas),
        "triangles": len(triangle_areas)==20 and all(math.isfinite(a) and a>0 for a in triangle_areas)
                     and all(all(math.isfinite(v) for v in n) and n[2]>0 for n in triangle_normals),
        "identity_transform": [list(row) for row in obj.matrix_world]==identity
                              and list(obj.location)==[0,0,0] and list(obj.rotation_euler)==[0,0,0]
                              and list(obj.scale)==[1,1,1] and not obj.modifiers and not obj.constraints,
        "units": bpy.context.scene.unit_settings.system=="METRIC"
                 and bpy.context.scene.unit_settings.scale_length==1
                 and bpy.context.scene.unit_settings.length_unit=="METERS",
        "artifact_identity": Path(bpy.data.filepath)==blend and digest(blend)==expected_blend_hash,
    }
    errors = [name for name, passed in checks.items() if not passed]
    if not errors:
        write_wireframes(root, vertices, edges)
    write_json(result_path, {
        "schema_version": 1, "stage": "verify", "status": "failed" if errors else "passed",
        "pid": os.getpid(), "blend_path": str(blend), "blend_sha256": digest(blend),
        "checks": checks, "errors": errors, "counts": counts,
        "max_coordinate_error_m": max_error, "vertices": vertices, "faces": faces,
        "edges": edges, "edge_face_incidence": [[list(e), incidence[e]] for e in edges],
        "face_normals": normals, "face_areas_m2": areas,
        "triangle_normals": triangle_normals, "triangle_areas_m2": triangle_areas,
        "visual_method": "Wireframe projection of actual reopened mesh; no Blender shading/render claim",
    })
    if errors:
        raise ValueError("Synthetic road validation failed: " + ", ".join(errors))


main()
