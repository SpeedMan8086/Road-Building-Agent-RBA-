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
from boundary.fixtures.oracle import reference,frame
import math
road=bpy.data.objects['Protected_Road']
pair=[reference('d',0,side) for side in ('left','right')]
t=frame('d',0)[2]
coords=[[p[0]-4*t[0],p[1]-4*t[1],p[2]] for p in pair]+pair
for vertex,co in zip(road.data.vertices,coords):vertex.co=co
road.data.update()
for name in ('Axis_H','Axis_V'):
 v=[reference('b',station,side) for station in (0,10,20,40) for side in ('left','right')]
 for i in (2,3,4,5):
  if name=='Axis_H':v[i][0]+=.2;v[i][1]+=.1
  else:v[i][2]+=.2
 add(name,v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(3)])
if sys.platform=='linux':
 from construction.blender.cloud_source import save_source
 save_source(root)
else:
 save(root)
