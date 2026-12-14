"""Labelled preflight denial evidence; these are not Blender execution results."""
import copy
from bridge.contracts import LabError
from boundary.geometry import BoundaryFit,connect
from boundary.plans import catalogue


def negative_cases():
    plans=catalogue();result={}
    def denied(name,call,reason):
        try:call()
        except LabError as exc:
            if reason not in str(exc):raise AssertionError((name,str(exc))) from exc
            result[name]={'state':'unresolved_blocked','execution':'pure Python preflight, no Blender process','reason':str(exc)}
        else:raise AssertionError('Invalid evidence accepted: '+name)
    e=copy.deepcopy(plans['partial']['evidence']);e['gap']=None
    denied('missing_elevation_without_authority',lambda:BoundaryFit(e),'Unresolved missing')
    e=copy.deepcopy(plans['partial']['evidence']);o=next(o for o in e['observations'] if o['xyz'][2] is None);o['xyz'][2]=8.;o['locked'][2]=True;o['status']='verified'
    denied('conflicting_verified_gap',lambda:BoundaryFit(e),'conflicts with observed')
    e=copy.deepcopy(plans['hairpin']['evidence']);e['observations'][1]['branch']='adjacent_hairpin_branch'
    denied('ambiguous_hairpin_branch',lambda:BoundaryFit(e),'Unresolved correspondence')
    e=copy.deepcopy(plans['hairpin']['evidence']);e['observations'][0]['xyz'][1]=-3
    denied('crossing_reversed_boundary',lambda:BoundaryFit(e),'Reversed/crossing')
    e=copy.deepcopy(plans['irregular_s']['evidence']);e['observations'][0]['feature']='painted_line'
    denied('paint_not_asphalt',lambda:BoundaryFit(e),'feature/status')
    e=copy.deepcopy(plans['irregular_s']['evidence']);e['observations'][1]['id']=e['observations'][0]['id']
    denied('duplicate_conflicting_observation',lambda:BoundaryFit(e),'Duplicate/conflicting')
    fit=BoundaryFit(plans['continuation']['evidence']);v,f,s,l=fit.build();t=fit.frame.at(0)[2]
    old=[(p[0]-4*t[0],p[1]-4*t[1],p[2]) for p in v[:2]]+v[:2];v[0]=(v[0][0]+.1,*v[0][1:])
    denied('incompatible_protected_connection',lambda:connect(old,[(0,1,3,2)],v,f),'seam discrepancy')
    denied('sampling_resource_limit',lambda:fit.build(max_faces=2),'budget')
    return result
