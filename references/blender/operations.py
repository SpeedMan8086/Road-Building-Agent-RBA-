"""Create only new isolated visual data in an authenticated source copy."""
import bpy
from boundary.geometry import BoundaryFit
from construction.blender.operations import install
from products.blender.operations import directional
from mutation.contracts import canonical
from geo.plans import ROAD,MAT,GUARD,ALIAS
from references.plans import package,dependencies
from bridge.contracts import LabError


def apply(request):
    p=request.checked().parameters
    objects=bpy.data.objects
    if ({o.name for o in objects}!=set(request.scope['protected_objects']) or
            objects[GUARD].data!=objects[ALIAS].data or MAT in bpy.data.materials):
        raise LabError('Unexpected protected scene')
    v,f,ss,ledger=BoundaryFit(p['evidence']).build()
    for r in p['evidence']['observations']:
        i=2*ss.index(r['station'])+int(r['side']=='right')
        v[i]=tuple(x if lock else old for x,old,lock in zip(r['xyz'],v[i],r['locked']))
    road=install(ROAD,v,f)
    road.data.materials.append(bpy.data.materials.new(MAT))
    layer=road.data.uv_layers.new(name='RoadUV')
    for item,uv in zip(layer.data,directional(v,[0]*len(f)),strict=True):
        item.uv=uv
    road['receipt_sha256']=request.receipt_sha256
    road['provenance']=canonical(package(p['case']).provenance).decode()
    road["lineage"]=canonical(dependencies(ledger["stations"],p)).decode()
    ledger.update(evidence_sha256=p['evidence_sha256'],plan_id=request.plan_id)
    record=install('Evidence_Record',[(300,0,0),(301,0,0),(301,1,0),(300,1,0)],[(0,1,2,3)])
    record['boundary_evidence']=canonical(ledger).decode()
