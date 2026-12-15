"""Independent reopened evidence validator. No boundary fitting imports."""
import copy,json,math
from types import SimpleNamespace
from bridge.contracts import LabError,finite_tree
from mutation.contracts import revision
from construction.validation import qualify_interpolation,qualify_sentinel,xyz,named,stored,topology_check,created_object_check,protected_diff
from boundary.fixtures.oracle import reference,frame,length


def stats(values):
    if not values:return {'count':0,'max':None,'mean':None,'rmse':None,'p95':None}
    a=[abs(x) for x in values];n=len(a)
    return {'count':n,'max':max(a),'mean':sum(a)/n,'rmse':math.sqrt(sum(x*x for x in a)/n),'p95':sorted(a)[math.ceil(.95*n)-1]}


def sample(stations,points,s):
    if s<stations[0]-1e-8 or s>stations[-1]+1e-8:raise LabError('Reference outside candidate coverage')
    for i,(a,b) in enumerate(zip(stations,stations[1:])):
        if a-1e-8<=s<=b+1e-8:
            t=(s-a)/(b-a);return [points[i][j]*(1-t)+points[i+1][j]*t for j in range(3)]
    raise LabError('Missing section')


def nearest(p,points):
    distances=[]
    for a,b in zip(points,points[1:]):
        d=[y-x for x,y in zip(a,b)];den=sum(x*x for x in d)
        if den<=0:raise LabError('Duplicate boundary points')
        t=max(0.,min(1.,sum((p[j]-a[j])*d[j] for j in range(3))/den))
        distances.append(math.dist(p,[a[j]+t*d[j] for j in range(3)]))
    return min(distances)


def section_metrics(pair,case,s):
    c,n,t=frame(case,s);l,r=pair;d=[a-b for a,b in zip(l,r)];w=sum(d[j]*n[j] for j in (0,1))
    return {'width':w,'bank':math.atan2(d[2],w),'skew':sum(d[j]*t[j] for j in (0,1)),
            'plan_separation':math.hypot(*d[:2]),'edge_length_3d':math.dist(l,r),'delta_z':d[2],
            'left_offset':sum((l[j]-c[j])*n[j] for j in (0,1)),'right_offset':sum((r[j]-c[j])*n[j] for j in (0,1)),
            'center_z':(l[2]+r[2])/2}


def analyze(stations,pairs,plan):
    case=plan['case'];edit=plan['edit'];obs=plan['evidence']['observations'];L=length(case)
    sides={};allrefs=sorted({L*i/256 for i in range(257)}|{o['station'] for o in obs});errors=[]
    for side,index in [('left',0),('right',1)]:
        points=[p[index] for p in pairs];distance=[];lateral=[];vertical=[];closest=[];rows=[]
        for s in allrefs:
            actual=sample(stations,points,s);expected=reference(case,s,side,edit);d=[a-b for a,b in zip(actual,expected)];n=frame(case,s)[1]
            distance.append(math.dist(actual,expected));lateral.append(sum(d[j]*n[j] for j in (0,1)));vertical.append(d[2]);closest.append(nearest(expected,points))
            rows.append({'parameter':s,'distance_m':distance[-1],'signed_lateral_m':lateral[-1],'vertical_m':d[2]})
        residual=[];anchor=[];raw=[];missing=0
        for o in (x for x in obs if x['side']==side):
            p=sample(stations,points,o['station']);target=reference(case,o['station'],side,edit)
            for j,v in enumerate(o['xyz']):
                if v is None:missing+=1;continue
                raw.append(abs(p[j]-v));residual.append(abs(p[j]-(v+target[j]-reference(case,o['station'],side)[j])))
                if o['locked'][j]:anchor.append(residual[-1])
        sides[side]={'held_out_reference_3d_m':stats(distance),'signed_lateral_m':{'min':min(lateral),'max':max(lateral),'mean':sum(lateral)/len(lateral),'absolute':stats(lateral)},
                     'vertical_m':stats(vertical),'closest_segment_m':stats(closest),'fit_residual_after_authorized_edit_m':stats(residual),
                     'raw_observation_component_difference_m':stats(raw),'anchor_deviation_m':max(anchor,default=0.),'missing_components':missing,'unmatched_observations':0,
                     'reference_coverage':1.,'observed_component_coverage':1-missing/(3*sum(o['side']==side for o in obs)), 'reference_samples':rows}
        if max(distance)>.04 or max(map(abs,vertical))>1e-5 or max(residual)>1e-5 or max(anchor,default=0)>1e-5:errors.append('boundary_deviation:'+side)
    widths=[];banks=[];sections=[]
    for s in allrefs:
        p=[sample(stations,[x[i] for x in pairs],s) for i in (0,1)]
        m=section_metrics(p,case,s);expected=section_metrics([reference(case,s,side,edit) for side in ('left','right')],case,s)
        widths.append(abs(m['width']-expected['width']));banks.append(abs(m['bank']-expected['bank']))
    if max(widths)>.04 or max(banks)>.001:errors.append('width_or_bank_deviation')
    for s,p in zip(stations,pairs):
        m=section_metrics(p,case,s)
        if m['width']<=0 or abs(m['skew'])>1e-5:errors.append('cross_section_correspondence')
        sections.append({'parameter':s,**m})
    # Independent reference-axis plan length, sampled (not mislabeled global X).
    centers=[frame(case,L*i/4096)[0] for i in range(4097)]
    chain=sum(math.dist(a,b) for a,b in zip(centers,centers[1:]))
    grade=[(b['center_z']-a['center_z'])/math.dist(frame(case,b['parameter'])[0],frame(case,a['parameter'])[0]) for a,b in zip(sections,sections[1:])]
    return {'sides':sides,'width_deviation_m':stats(widths),'bank_deviation_rad':stats(banks),'sections':sections,'reference_axis_plan_length_m':chain,
            'length_method':'4096-panel reference XY polyline; parameter is not necessarily chainage','grade_min':min(grade),'grade_max':max(grade)},errors


def check_ledger(obj,request):
    if set(obj['custom'])!={'boundary_evidence'}:raise LabError('Unexpected evidence carrier metadata')
    try:l=json.loads(obj['custom']['boundary_evidence'])
    except (KeyError,TypeError,ValueError) as exc:raise LabError('Missing persisted evidence/provisional ledger') from exc
    p=request.parameters;e=p['evidence'];gap=e['gap'];stations=l['stations']
    if (set(l)!= {'schema_version','candidate_status','review_required','observed_ids','gap','stations','evidence_sha256','plan_id'}
        or l['schema_version']!=1 or l['review_required'] is not True or l['gap']!=gap or l['plan_id']!=request.plan_id
        or l['evidence_sha256']!=p['evidence_sha256'] or l['observed_ids']!=[o['id'] for o in e['observations']]
        or l['candidate_status']!=('provisional' if gap else 'derived_complete') or not 2<=len(stations)<=257):raise LabError('Contradictory evidence ledger')
    parameters=[r['parameter'] for r in stations]
    if parameters[0]!=0 or parameters[-1]!=length(p['case']) or any(b<=a for a,b in zip(parameters,parameters[1:])):raise LabError('Invalid station identity/order')
    for i,r in enumerate(stations):
        s=r['parameter'];prov=bool(gap and gap['start']<s<gap['end'])
        expected_links={}
        for side in ('left','right'):
            records=[o for o in e['observations'] if o['side']==side]
            prev=max((o for o in records if o['station']<=s),key=lambda o:o['station'])
            nxt=min((o for o in records if o['station']>=s),key=lambda o:o['station'])
            expected_links[side]=list(dict.fromkeys([prev['id'],nxt['id']]))
        if r!={'geometry_id':f'section-{i:04d}','parameter':s,'sources':expected_links,'status':'provisional' if prov else 'derived','review_required':True,'missing_property':gap['side']+'_z' if prov else None,'uncertainty_m':None}:raise LabError('Observation identity/provisional status lost')
    if request.plan_id!='axis_controls' and any(not any(abs(o['station']-s)<1e-10 for s in parameters) for o in e['observations']):raise LabError('One-sided anchor omitted')
    if xyz(obj)!=[[300.,0.,0.],[301.,0.,0.],[301.,1.,0.],[300.,1.,0.]] or [f['indices'] for f in obj['mesh']['faces']]!=[[0,1,2,3]]:raise LabError('Evidence carrier geometry changed')
    return l,parameters


def validate(before,after,request=None):
    finite_tree(before);finite_tree(after)
    if request is None:
        return {'status':'passed' if before==after else 'failed','errors':[] if before==after else ['recovery_semantic_mismatch'],'before_revision':revision(before),'after_revision':revision(after),'metrics':{}}
    request.checked();p=request.parameters;a=named(after);b=named(before);errors=[];metrics={}
    if request.plan_id=='axis_controls':
        normalized=copy.deepcopy(after)
        for name,axes in [('Axis_H',(0,1)),('Axis_V',(2,))]:
            obj=named(normalized)[name]
            for i in (2,3,4,5):
                for axis in axes:obj['mesh']['vertices'][i]['co'][axis]=b[name]['mesh']['vertices'][i]['co'][axis]
            obj['properties']['dimensions']=b[name]['properties']['dimensions']
        proxy=SimpleNamespace(scope={**request.scope,'edit_objects':[]},plan_id=request.plan_id)
        errors+=protected_diff(before,normalized,proxy)
    else:errors+=protected_diff(before,after,request)
    for name in request.scope['create_objects']:errors+=created_object_check(a[name])
    ledger,stations=check_ledger(a['Evidence_Record'],request)
    if request.plan_id=='axis_controls':
        for name in ('Axis_H','Axis_V'):
            errors+=topology_check(a[name]);v=xyz(a[name]);expected=[reference('b',s,side) for s in (0,10,20,40) for side in ('left','right')]
            deviation=max(math.dist(x,y) for x,y in zip(v,expected))
            if deviation>1e-5:errors.append('axis_expected_coordinates:'+name)
            metrics[name]={'max_error_m':deviation,'before':xyz(b[name]),'after':v,'locked_components_exact':True}
    else:
        o=a[p['target']];v=xyz(o);errors+=topology_check(o)
        if p['append_existing']:v=v[2:]
        if len(v)!=2*len(stations):raise LabError('Station geometry identities mismatch')
        pairs=[v[i:i+2] for i in range(0,len(v),2)];metrics,errs=analyze(stations,pairs,p);errors+=errs
        metrics['topology']=o['derived']['topology']['counts'];metrics['triangles']=len(o['derived']['triangles']);metrics['seam_deviation_m']=0.
        if p['append_existing']:
            seam=max(math.dist(x,y) for x,y in zip(xyz(b[p['target']])[-2:],pairs[0]));metrics['seam_deviation_m']=seam
            if seam!=0:errors.append('protected_seam_changed')
        uniform=sorted({length(p['case'])*i/math.ceil(length(p['case'])/.5) for i in range(math.ceil(length(p['case'])/.5)+1)}|{o['station'] for o in p['evidence']['observations']})
        upairs=[[reference(p['case'],s,side,p['edit']) for side in ('left','right')] for s in uniform]
        um,ue=analyze(uniform,upairs,p)
        metrics['uniform_reference_baseline']={'quads':len(uniform)-1+int(p['append_existing']),'max_boundary_error_m':max(v['held_out_reference_3d_m']['max'] for v in um['sides'].values()),'kind':'independent analytic reference sampled at <=0.5 parameter units plus controls, not Blender run'}
        metrics['station_count']=len(stations)+int(p['append_existing'])
    metrics['candidate_status']=ledger['candidate_status'];metrics['review_required']=True;metrics['evidence_sha256']=p['evidence_sha256'];metrics['gap']=ledger['gap']
    return {'status':'failed' if errors else 'passed','errors':sorted(set(errors)),'before_revision':revision(before),'after_revision':revision(after),'metrics':metrics}


def qualify_source(snapshot):
    qualify_sentinel(snapshot, subdivision=True)
    objects=named(snapshot)
    names={'Protected_Road','Protected_Sentinel','Interpolation_H','Interpolation_V','Interpolation_L','Interpolation_Sharp','Axis_H','Axis_V'}
    if set(objects)!=names:raise LabError('Unknown boundary source')
    pair=[reference('d',0,side) for side in ('left','right')];t=frame('d',0)[2]
    expected=[[p[0]-4*t[0],p[1]-4*t[1],p[2]] for p in pair]+pair
    if len(xyz(objects['Protected_Road']))!=len(expected) or max(math.dist(a,b) for a,b in zip(expected,xyz(objects['Protected_Road'])))>1e-5:raise LabError('Wrong protected translated/rotated source')
    for name in names-{'Protected_Sentinel'}:
        if topology_check(objects[name]):raise LabError('Source topology')
    qualify_interpolation(objects)
    for name in ('Axis_H','Axis_V'):
        expected=[reference('b',s,side) for s in (0,10,20,40) for side in ('left','right')]
        for i in (2,3,4,5):
            if name=='Axis_H':expected[i][0]+=.2;expected[i][1]+=.1
            else:expected[i][2]+=.2
        if len(xyz(objects[name]))!=len(expected) or max(math.dist(a,b) for a,b in zip(expected,xyz(objects[name])))>1e-5:raise LabError('Wrong constrained source geometry')
    for scene in snapshot['scenes']:
        if scene['units']['system']!='METRIC' or scene['units']['scale_length']!=1.:raise LabError('Source units')
    return validate(snapshot,snapshot)
