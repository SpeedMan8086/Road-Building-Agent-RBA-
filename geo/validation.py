"""Independent reopened geometry checks using the precommitted analytical truth."""
import copy
import json
import math
import struct
from bridge.contracts import LabError
from construction.validation import qualify_sentinel,named,xyz
from boundary.validation import validate as baseline,stats
from boundary.fixtures.oracle import frame,reference
from mutation.contracts import revision
from geo.plans import GUARD,ALIAS,MAT,ROAD,dependencies
from geo.sources import Grid,read,REGISTRY


def qualify_source(snapshot):
    qualify_sentinel(snapshot, subdivision=False)
    objects=named(snapshot)
    if (set(objects)!={GUARD,ALIAS,'Protected_Sentinel'} or
            objects[GUARD]['mesh']!=objects[ALIAS]['mesh'] or
            xyz(objects[GUARD])!=[[0,0,0],[1,0,0],[0,0,1]] or
            xyz(objects['Protected_Sentinel'])!=[[0,0,0],[2,0,0],[2,2,0],[0,2,0]] or
            len(snapshot['scenes'])!=1 or snapshot['scenes'][0]['units']['system']!='METRIC' or
            snapshot['scenes'][0]['units']['scale_length']!=1):
        raise LabError('Unrecognized source or guard')
    return baseline(snapshot,snapshot)


def measure(obj,metrics,provenance,case):
    vertices=xyz(obj)
    sections=metrics['sections']
    ss=[s['parameter'] for s in sections]
    errors=[]
    inverse=[]
    for prop in provenance['properties']:
        i=2*ss.index(prop['station'])+int(prop['side']=='right')
        v=vertices[i]
        if prop['value'] is None:
            continue
        for actual,value in zip(v[:2] if prop['component']=='XY' else v[2:],
                                prop['value'] if prop['component']=='XY' else [prop['value']],strict=True):
            if actual!=struct.unpack('f',struct.pack('f',value))[0]:
                errors.append('locked_component')
    for row in read(REGISTRY['survey'],case,'inspect'):
        x,y,z=vertices[2*ss.index(row['station'])+int(row['side']=='right')]
        inverse.append(math.dist((100+y,200-x),row['en']))
    if max(inverse)>1e-5:
        errors.append('grid_roundtrip')
    grid=Grid(case)
    grades=[]
    samples=[]
    uv=[]
    total=0.
    for i,s in enumerate(ss):
        center=frame(case,s)[0]
        pair=vertices[2*i:2*i+2]
        mid=[(a+b)/2 for a,b in zip(*pair)]
        truth=sum(reference(case,s,side)[2] for side in ('left','right'))/2
        for role,p in zip(('axis','left','right'),(center,*pair)):
            sample=grid.sample((100+p[1],200-p[0]))
            delta=None if role=='axis' or sample['blocked'] else sample['height']-p[2]
            samples.append(dict(sample,role=role,s=s,grid_minus_edge_m=delta))
        sections[i].update(midpoint=mid,crossfall=sections[i]['delta_z']/sections[i]['width'])
        if i:
            sections[i]['grade']=(mid[2]-prev[2])/math.dist(center,prev_axis)
            distance=math.dist(center,prev_axis)
            grades.append(abs((mid[2]-prev[2])-(truth-prev_truth))/distance)
            end=total+math.dist(prev,mid)/4
            uv.extend([(0,total),(1,total),(1,end),(0,end)])
            total=end
        prev,prev_truth,prev_axis=mid,truth,center
    if max(grades)>1e-5:
        errors.append('grade')
    layers=obj['mesh']['uv']
    if (len(layers)!=1 or layers[0]['name']!='RoadUV' or len(layers[0]['values'])!=len(uv)
            or any(math.dist(a,b)>1e-5 for a,b in zip(layers[0]['values'],uv))):
        errors.append('directional_uv')
    metrics.update(inverse_grid_error_m=stats(inverse),grade_error=stats(grades),grid_comparison=samples,
                   grid_bank_status='unresolved',exact_locks='locked_component' not in errors)
    return errors


def validate(before,after,request=None):
    if request is None:
        return baseline(before,after)
    request.checked()
    qualify_source(before)
    p=request.parameters
    candidate=copy.deepcopy(after)
    obj=named(candidate)[ROAD]
    provenance=json.loads(obj['custom']['provenance'])
    rows=json.loads(named(candidate)['Evidence_Record']['custom']['boundary_evidence'])['stations']
    if (json.loads(obj['custom']['lineage'])!=dependencies(rows,p['hypothesis'])
            or set(obj['custom'])!={'provenance','lineage'} or revision(provenance)!=p['provenance_sha256']
            or obj['materials']!=[MAT] or obj['mesh']['name']!=ROAD+'_Mesh'
            or any(f['properties']['material_index']!=0 for f in obj['mesh']['faces'])):
        raise LabError('Changed visual assignment or provenance')
    material=next(m for m in candidate['materials'] if m['name']==MAT)
    if material['nodes'] or material['custom']:
        raise LabError('Unexpected material data')
    candidate['materials'].remove(material)
    obj['materials']=[]
    real=named(after)[ROAD]
    obj['mesh']['uv']=[]
    # ENG-006 checks object inventory, protected state, topology, controls,
    # station identity and the provisional ledger against the analytical oracle.
    result=baseline(before,candidate,request)
    result['after_revision']=revision(after)
    result['errors']+=measure(real,result['metrics'],provenance,p['case'])
    result['status']='failed' if result['errors'] else 'passed'
    return result
