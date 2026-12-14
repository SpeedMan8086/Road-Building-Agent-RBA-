"""Fixed engineering-only UV compatibility test on two newly created quads."""

import math
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.contracts import workspace_file,write_json

root=Path(sys.argv[sys.argv.index("--")+1])
output=workspace_file(root,"builtin_uv_test.json")
for obj in list(bpy.data.objects): bpy.data.objects.remove(obj,do_unlink=True)
mesh=bpy.data.meshes.new("SyntheticUV")
mesh.from_pydata([(0,0,0),(1,0,0),(2,0,0),(0,1,0),(1,1,0),(2,1,0)],[],[(0,1,4,3),(1,2,5,4)])
obj=bpy.data.objects.new("SyntheticUV",mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
layer=mesh.uv_layers.new(name="UVTest")
expected=[[0,0],[1,0],[1,1],[0,1],[1,0],[2,0],[2,1],[1,1]]
for loop,value in zip(layer.data,expected[:4]+[[0,0]]*4):
    loop.uv=value
    loop.select=True
    loop.select_edge=True
mesh.polygons.active=0
for polygon in mesh.polygons: polygon.select=True
original=[list(v.co) for v in mesh.vertices]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
follow=bpy.ops.uv.follow_active_quads(mode="LENGTH_AVERAGE")
bpy.ops.object.mode_set(mode="OBJECT")
measured=[list(loop.uv) for loop in mesh.uv_layers.active.data]
if follow!={"FINISHED"} or any(math.dist(a,b)>1e-6 for a,b in zip(measured,expected)):
    raise ValueError("Follow Active Quads did not match independent rectangular UV expectation")
if [list(v.co) for v in mesh.vertices]!=original:
    raise ValueError("UV operator changed stored geometry")
bpy.ops.object.mode_set(mode="EDIT")
cube=bpy.ops.uv.cube_project(cube_size=2,correct_aspect=False)
bpy.ops.object.mode_set(mode="OBJECT")
cube_values=[list(loop.uv) for loop in mesh.uv_layers.active.data]
if (cube!={"FINISHED"} or len(cube_values)!=8 or not all(math.isfinite(c) for uv in cube_values for c in uv)
        or [list(v.co) for v in mesh.vertices]!=original):
    raise ValueError("Cube Projection smoke check failed")
write_json(output,{"status":"passed","blender":bpy.app.version_string,"context":"background; selected mesh faces; edit mode; active reference face",
                   "follow_active_quads":{"mode":"LENGTH_AVERAGE","expected":expected,"observed":measured},
                   "cube_project":{"cube_size":2,"correct_aspect":False,"values":cube_values,"qualification":"finite UV/unchanged geometry smoke only"},
                   "limitations":"No interactive add-on, RTP texture scale or general production UV qualification; no saved production scene"})
