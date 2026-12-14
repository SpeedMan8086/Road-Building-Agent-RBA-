from pathlib import Path
import sys, math, json
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,save
from construction.blender.operations import install
from construction.geometry import seed,extrude
from boundary.geometry import BoundaryFit
from boundary.plans import catalogue
from products.plans import VIS

root,_=job()
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj,do_unlink=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.length_unit='METERS'
for i,(origin,h,w,d) in enumerate([((0,0,0),0,6,4),((10,20,2),math.pi/2,4,3)]):
    v,f=seed(origin,h,w,d)
    v,f=extrude(v,f,(2,3),(d*math.cos(h),d*math.sin(h),0),w,h)
    install(VIS[i],v,f)
plan=catalogue()['irregular_s']
v,f,s,ledger=BoundaryFit(plan['evidence']).build()
install(VIS[2],v,f)['survey']=json.dumps(ledger,sort_keys=True)
v,f=seed((0,0,0),0,6,4)
v,f=extrude(v,f,(2,3),(5,0,.5),6,0)
install(VIS[3],v,f)
for i in (0,1):
    install(VIS[4+i],v[2*i:2*i+4],[(0,1,3,2)])
mat=bpy.data.materials.new('Protected')
for i,name in enumerate(['Protected_Sentinel','Shared']):
    obj=install(name,v[:4],[(0,1,3,2)])
    obj.location=(100,100+i*10,5)
    obj['guard']='immutable'
    obj.data.materials.append(mat)
    layer=obj.data.uv_layers.new(name='Guard')
    for item,uv in zip(layer.data,[(0,0),(1,0),(1,1),(0,1)]):
        item.uv=uv
    obj.modifiers.new('Guard','SUBSURF').levels=1
save(root)
