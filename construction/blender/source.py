"""Fixed synthetic source with protected seam/sentinel and interpolation evidence."""
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job
from construction.blender.sentinel import configure,save_construction
root,data=job()
if sys.platform == 'win32':
    from construction.blender.sentinel import prepare_factory
    prepare_factory(bpy, data)
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
for c in list(bpy.data.collections):bpy.data.collections.remove(c)
bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1.;bpy.context.scene.unit_settings.length_unit='METERS'
def add(name,v,f):
 m=bpy.data.meshes.new(name+'_Mesh');m.from_pydata(v,[],f);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
add('Protected_Road',[(-4,3,0),(-4,-3,0),(0,3,0),(0,-3,0)],[(0,1,3,2)])['protected_scope']='first four vertices and first quad'
s=add('Protected_Sentinel',[(0,0,0),(2,0,0),(2,2,0),(0,2,0)],[(0,1,2,3)])
s.location=(300,300,5);s['rtp_protected']='ENG005 synthetic sentinel'
mat=bpy.data.materials.new('Sentinel_Material');s.data.materials.append(mat)
u=s.data.uv_layers.new(name='Sentinel_UV')
for x,v in zip(u.data,[(0,0),(1,0),(1,1),(0,1)]):x.uv=v
mod=s.modifiers.new('Sentinel_Subdivision','SUBSURF')
configure(s,mat,mod)
for name in ('Interpolation_H','Interpolation_V','Interpolation_L','Interpolation_Sharp'):
 horizontal=name in ('Interpolation_H','Interpolation_L')
 ys=[0,3,0,0] if horizontal else [0,0,0,0]
 zs=[0,.2,.7,1] if horizontal else [0,1,.7,2]
 v=[]
 for x,y,z in zip([0,2,5,9],ys,zs):v.extend([(x,y+.5,z),(x,y-.5,z)])
 add(name,v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)])
if sys.platform=='linux':
 from construction.blender.cloud_source import save_source
 save_source(root)
else:
 save_construction(root,creating=True)
