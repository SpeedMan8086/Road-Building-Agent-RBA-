"""Independent allowed-diff validation; the mutation worker does not import this."""
import copy
import math
from pathlib import Path
from bridge.contracts import LabError, finite_tree, bounded_json
from bridge.geometry import covers_faces
from mutation.contracts import OBJECT, revision

ROOT=Path(__file__).resolve().parents[1]


def vertices(s):
    return [v['co'] for v in next(o for o in s['objects'] if o['name']==OBJECT)['mesh']['vertices']]


def stored(s):
    r=copy.deepcopy(s)
    for o in r['objects']: o.pop('derived')
    return r


def vector3(values):
    return (type(values) is list and len(values)==3
            and all(type(x) in (int,float) and math.isfinite(x) for x in values))


def validate(before, after, *, changed):
    finite_tree(before); finite_tree(after)
    expected=bounded_json(ROOT/'mutation/fixtures/span_expected.json',65536)
    errors=[]
    try:
        b,a=stored(before),stored(after)
        bv,av=vertices(b),vertices(a)
        if len(av)!=22 or len(bv)!=22: raise LabError('Wrong road vertex count')
        if not all(vector3(v) for v in bv+av):
            raise LabError('Malformed position')
        for i,(old,new) in enumerate(zip(bv,av)):
            if changed and i in range(8,14):
                if old[0]!=new[0] or old[2]!=new[2]: errors.append(f'locked_axis:{i}')
                if abs(new[1]-expected['expected_vertices'][i][1])>1e-5: errors.append(f'target_y:{i}')
                new[1]=old[1]  # Only authorized semantic difference is removed.
            elif old!=new: errors.append(f'protected_vertex:{i}')
        if a!=b: errors.append('protected_stored_semantics')
        road=next(o for o in after['objects'] if o['name']==OBJECT)
        m=road['mesh']; d=road['derived']
        if [p['indices'] for p in m['faces']]!=expected['expected_faces']: errors.append('face_indices')
        if sorted(sorted(e['indices']) for e in m['edges'])!=expected['canonical_edges']: errors.append('edge_indices')
        counts=d['topology']['counts']
        for key,value in {'vertices':22,'edges':31,'faces':10,'boundary_edges':22,'interior_edges':9,
                          'components':1,'loose_vertices':0,'loose_edges':0}.items():
            if counts.get(key)!=value: errors.append('counts:'+key)
        triangles=d['triangles']
        if not covers_faces(expected['expected_faces'], triangles):
            errors.append('triangles')
        for kind,count in (('face',10),('triangle',20)):
            areas=d[kind+'_areas']
            normals=d[kind+'_normals']
            if (type(areas) is not list or len(areas)!=count or
                    not all(type(x) in (int,float) and x>0 for x in areas)):
                errors.append(kind+'_areas')
            if (type(normals) is not list or len(normals)!=count or
                    not all(vector3(n) and n[2]>0 for n in normals)):
                errors.append(kind+'_normals')
        # Recheck the fixture's complete explicit coordinate oracle, independent of worker formula.
        oracle=expected['expected_vertices'] if changed else bounded_json(ROOT/'lab/fixtures/road001.json',65536)['expected_vertices']
        actual=vertices(after)
        if any(abs(x-y)>1e-5 for v,w in zip(actual,oracle) for x,y in zip(v,w)): errors.append('coordinate_oracle')
        spans=[]
        for i in range(11):
            l,r=actual[2*i:2*i+2]; bl,br=vertices(before)[2*i:2*i+2]
            if abs((l[1]+r[1]-bl[1]-br[1])/2)>1e-5: errors.append(f'center_y:{i}')
            spans.append({'station':i,'before_span_m':bl[1]-br[1],'after_span_m':l[1]-r[1],
                          'center_y':(l[1]+r[1])/2,'delta_z':l[2]-r[2],
                          'before_crossfall_degrees':math.degrees(math.atan2(bl[2]-br[2],bl[1]-br[1])),
                          'after_crossfall_degrees':math.degrees(math.atan2(l[2]-r[2],l[1]-r[1]))})
    except (KeyError,TypeError,ValueError,StopIteration,IndexError,OverflowError) as exc:
        raise LabError('Malformed semantic snapshot') from exc
    return {'status':'failed' if errors else 'passed','errors':sorted(set(errors)),
            'before_revision':revision(before),'after_revision':revision(after), 'measurements':spans,
            'counts':counts}


def qualify_source(s, guard):
    result=validate(s,s,changed=False)
    if result['status']!='passed': raise LabError('Original road oracle failed: '+str(result['errors']))
    e=bounded_json(ROOT/'mutation/fixtures/span_expected.json',65536)
    if len(s['objects'])!=(2 if guard else 1): raise LabError('Unapproved object inventory')
    road=next(o for o in s['objects'] if o['name']==OBJECT)
    for key,value in [('location',[0,0,0]),('rotation_euler',[0,0,0]),('scale',[1,1,1])]:
        if road['properties'][key]!=value: raise LabError('Original transform mismatch')
    if type(s['scenes']) is not list or len(s['scenes'])!=1:
        raise LabError('Unapproved scene inventory')
    for scene in s['scenes']:
        for key,value in e['units'].items():
            if type(scene['units'][key]) is bool or scene['units'][key]!=value: raise LabError('Original units mismatch')
    if guard:
        o=next(o for o in s['objects'] if o['name']=='Protected_Sentinel')
        g=e['guard']
        if ([v['co'] for v in o['mesh']['vertices']]!=g['vertices'] or o['properties']['location']!=g['location']
                or o['materials']!=[g['material']] or o['collections']!=[g['collection']]
                or o['custom']!=g['custom_property'] or o['mesh']['uv'][0]['values']!=g['uv']
                or [p['indices'] for p in o['mesh']['faces']]!=g['faces']):
            raise LabError('Independent sentinel oracle failed')
    return result
