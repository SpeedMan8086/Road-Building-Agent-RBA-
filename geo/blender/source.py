"""Fixed synthetic source with protected seam/sentinel and interpolation evidence."""
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,save
from construction.blender.sentinel import configure
root,data=job()
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1.;bpy.context.scene.unit_settings.length_unit='METERS'
def add(name,v,f):
 m=bpy.data.meshes.new(name+'_Mesh');m.from_pydata(v,[],f);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
s=add('Protected_Sentinel',[(0,0,0),(2,0,0),(2,2,0),(0,2,0)],[(0,1,2,3)])
s.location=(300,300,5);s['rtp_protected']='ENG005 synthetic sentinel'
mat=bpy.data.materials.new('Sentinel_Material');s.data.materials.append(mat)
u=s.data.uv_layers.new(name='Sentinel_UV')
for x,v in zip(u.data,[(0,0),(1,0),(1,1),(0,1)]):x.uv=v
configure(s,mat,None)
from geo.plans import GUARD,ALIAS
guard=add(GUARD,[(0,0,0),(1,0,0),(0,0,1)],[(0,1,2)])
guard.location=(310,310,0)
alias=bpy.data.objects.new(ALIAS,guard.data)
bpy.context.scene.collection.objects.link(alias)
alias.location=(320,310,0)
if sys.platform=='linux':
 from construction.blender.cloud_source import save_source
 save_source(root)
else:
 save(root)
