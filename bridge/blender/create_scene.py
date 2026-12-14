"""Fixed synthetic RTP inspection fixture; never opens an existing project."""

import math
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.contracts import workspace_file

root = Path(sys.argv[sys.argv.index("--") + 1])
output = workspace_file(root, "rtp_scene001.blend")
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
for collection in list(bpy.data.collections):
    bpy.data.collections.remove(collection)
scene = bpy.context.scene
scene.name = "RTP_Inspection_001"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1
scene.unit_settings.length_unit = "METERS"


def collection(name, parent):
    item = bpy.data.collections.new(name)
    parent.children.link(item)
    return item


root_collection = collection("RTP_Lab", scene.collection)
roads = collection("Roads", root_collection)
infrastructure = collection("Infrastructure", root_collection)
gutters = collection("Gutters", infrastructure)
walls = collection("Walls", infrastructure)
environment = collection("Environment", root_collection)
diagnostics = collection("Diagnostics", root_collection)
materials = {name: bpy.data.materials.new(name) for name in
             ("Asphalt_Test", "Marking_Test", "Physics_Test", "Concrete_Test", "Terrain_Test")}


def mesh_object(name, vertices, faces, target, material_names=(), edges=()):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.from_pydata(vertices, edges, faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    target.objects.link(obj)
    for material in material_names:
        mesh.materials.append(materials[material])
    return obj


road_vertices = [(0,1,0),(0,-1,0),(2,1,0),(2,-1,0),(4,1,0),(4,-1,0)]
road_faces = [(0,1,3,2),(2,3,5,4)]
visual = mesh_object("LAB_VisualRoad_001", road_vertices, road_faces, roads, ("Asphalt_Test", "Marking_Test"))
visual.location = (10,20,1)
visual.rotation_euler.z = math.pi/2
visual.scale = (2,1,1)
visual.data.polygons[1].material_index = 1
uv = visual.data.uv_layers.new(name="RoadUV")
for loop, value in zip(uv.data, [(0,1),(0,0),(.5,0),(.5,1),(.5,1),(.5,0),(1,0),(1,1)]):
    loop.uv = value
modifier = visual.modifiers.new("LabSubdivision", "SUBSURF")
modifier.levels, modifier.render_levels, modifier.show_viewport = 1, 2, False
physics = mesh_object("1ROAD_PHYSICSROAD_001", road_vertices, road_faces, roads, ("Physics_Test",))
physics.location.z = -0.001
mesh_object("1ROAD_Gutter_001", [(0,1,0),(4,1,0),(4,1.65,0),(0,1.65,0)], [(0,1,2,3)], gutters, ("Concrete_Test",))
mesh_object("1WALL_LABWall_001", [(0,1.65,0),(4,1.65,0),(4,1.65,2),(0,1.65,2)], [(0,1,2,3)], walls, ("Concrete_Test",))
mesh_object("1GRASS_LABTerrain_001", [(0,2,0),(4,2,0),(0,6,1)], [(0,1,2)], environment, ("Terrain_Test",))
mesh_object("Defect_Test", [(0,0,0),(1,0,0),(0,1,0),(0,-1,0),(0,0,1),(3,3,3),(4,3,3),(9,9,9)],
            [(0,1,2),(1,0,3),(0,1,4)], diagnostics, edges=[(5,6)])
marker = bpy.data.objects.new("SurveyMarker_Test", None)
diagnostics.objects.link(marker)
marker.location = (2,3,4)
bpy.context.preferences.filepaths.save_version = 0
if bpy.ops.wm.save_as_mainfile(filepath=str(output), check_existing=True) != {"FINISHED"}:
    raise ValueError("Fixture save unsuccessful")
