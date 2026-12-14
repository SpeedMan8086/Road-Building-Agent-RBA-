"""Fixed engineering Blender boundary adapter, consuming evidence not oracle."""
import json
import bpy
from boundary.geometry import BoundaryFit,constrain,connect,elevation_constraint
from construction.blender.operations import install


def apply(request):
    p=request.parameters;fit=BoundaryFit(p['evidence'])
    for constraint in p['section_constraints']:
        elevation_constraint(*fit.pair(constraint['station']),constraint['center_z'],constraint['bank'],locked=(0,1))
    if request.plan_id=='axis_controls':
        stations=[0.,10.,20.,40.];proposed=[v for s in stations for v in fit.pair(s)]
        for name,mode in [('Axis_H','horizontal'),('Axis_V','vertical')]:
            o=bpy.data.objects[name];current=[tuple(v.co) for v in o.data.vertices]
            result=constrain(current,proposed,mode,(0,1,6,7))
            for v,co in zip(o.data.vertices,result):v.co=co
            o.data.update()
        ledger=fit.provenance(stations)
    else:
        v,f,stations,ledger=fit.build(p['edit'],p['max_faces'])
        if p['append_existing']:
            o=bpy.data.objects[p['target']]
            v,f=connect([tuple(x.co) for x in o.data.vertices],[tuple(x.vertices) for x in o.data.polygons],v,f)
        install(p['target'],v,f,p['append_existing'])
    ledger['evidence_sha256']=p['evidence_sha256'];ledger['plan_id']=request.plan_id
    record=install('Evidence_Record',[(300,0,0),(301,0,0),(301,1,0),(300,1,0)],[(0,1,2,3)])
    record['boundary_evidence']=json.dumps(ledger,sort_keys=True,separators=(',',':'),allow_nan=False)
