"""Augment only a freshly constructed approved synthetic fixture."""
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,open_input,save_guard
root,data=job();open_input(root,data)
c=bpy.data.collections.new('Protected_Collection');bpy.context.scene.collection.children.link(c)
m=bpy.data.meshes.new('Protected_Mesh');m.from_pydata([(0,0,0),(2,0,0),(2,2,0),(0,2,0)],[],[(0,1,2,3)]);m.update()
o=bpy.data.objects.new('Protected_Sentinel',m);c.objects.link(o);o.location=(70,5,2)
o['rtp_protected']='ENG004 synthetic sentinel'
mat=bpy.data.materials.new('Protected_Material');mat.diffuse_color=(.2,.3,.4,1);m.materials.append(mat)
u=m.uv_layers.new(name='Protected_UV')
for item,value in zip(u.data,[(0,0),(1,0),(1,1),(0,1)]):item.uv=value
mod=o.modifiers.new('Protected_Subdivision','SUBSURF');mod.levels=1;mod.render_levels=2;mod.show_viewport=False
save_guard(root,creating=True)
