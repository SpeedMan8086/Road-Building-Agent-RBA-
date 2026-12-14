"""Fixed synthetic road creator. No user scripts or existing .blend inputs."""

from pathlib import Path
import os
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.contracts import digest, load_fixture, workspace_file, write_json


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 3 or args[2] not in ("nominal", "coordinate_shift"):
        raise ValueError("Expected workspace, pinned fixture hash, fixed test case")
    root, fixture_hash, case = Path(args[0]), args[1], args[2]
    fixture = load_fixture(workspace_file(root, "fixture.json", existing=True), fixture_hash)
    output = workspace_file(root, "road001.blend")
    result = workspace_file(root, "create.json")
    if bpy.context.preferences.filepaths.use_scripts_auto_execute:
        raise ValueError("Auto-execution must be disabled")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    vertices = []
    for x, y, z, span, delta_z in fixture["stations"]:
        vertices.extend(((x, y + span / 2, z + delta_z / 2),
                         (x, y - span / 2, z - delta_z / 2)))
    # Intentional fixed negative fixture, never applied to an existing project.
    if case == "coordinate_shift":
        x, y, z = vertices[0]
        vertices[0] = (x, y, z + 0.01)
    faces = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(10)]
    mesh = bpy.data.meshes.new("RBA_LAB_Road_001_Mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(fixture["object_name"], mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0
    bpy.context.scene.unit_settings.length_unit = "METERS"
    bpy.context.preferences.filepaths.save_version = 0
    saved = bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=True)
    if saved != {"FINISHED"} or not output.is_file() or output.stat().st_size == 0:
        raise ValueError("Blender did not save a nonempty project")
    write_json(result, {"schema_version": 1, "stage": "create", "status": "passed",
                       "pid": os.getpid(), "case": case, "blend_path": str(output),
                       "blend_sha256": digest(output), "size_bytes": output.stat().st_size})


main()
