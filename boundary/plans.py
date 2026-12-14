"""Fixed reviewed evidence plans; no arbitrary path, script or self-authority."""
from pathlib import Path
import json,copy,hashlib,math

ROOT=Path(__file__).resolve().parents[1]
def catalogue():
    evidence=json.loads((ROOT/'boundary/fixtures/observations.json').read_text())
    result={}
    for plan,case,edit in [('asymmetric_z','a','lock_z'),('asymmetric_bank','a','keep_bank'),('irregular_s','b',None),('hairpin','c',None),('continuation','d',None),('partial','e',None),('axis_controls','b',None)]:
        e=copy.deepcopy(evidence[case])
        if edit:
            for record in e['observations']:
                if record['side']=='right':
                    record['locked']=[False,False,edit=='lock_z'];record['status']='observed'
        digest=hashlib.sha256(json.dumps(e,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
        result[plan]={'case':case,'evidence':e,'evidence_sha256':digest,'edit':edit,'target':'Protected_Road' if plan=='continuation' else 'Boundary_Road',
                      'evidence_contract':{'schema_version':1,'units':'meters','angles':'radians','station_definition':'explicit_survey_parameter','vertical':'Z','handedness':'right'},
                      'section_constraints':[{'station':0.,'center_z':0.,'bank':math.atan2(.3,5.5)},{'station':20.,'center_z':.4,'bank':0.},{'station':40.,'center_z':.8,'bank':math.atan2(-.3,6.3)}] if plan=='irregular_s' else [],
                      'append_existing':plan=='continuation','max_faces':256,'uncertainty_policy':'provisional_review_required' if plan=='partial' else 'no_missing_components'}
    return result


def scope(plan_id):
    return {'create_objects':['Evidence_Record']+([] if plan_id in ('continuation','axis_controls') else ['Boundary_Road']),
            'edit_objects':['Protected_Road'] if plan_id=='continuation' else ['Axis_H','Axis_V'] if plan_id=='axis_controls' else [],
            'vertices':[2,3,4,5] if plan_id=='axis_controls' else [],'terminal_edge':[2,3] if plan_id=='continuation' else [],
            'locked_axes':['Axis_H:Z','Axis_V:XY'] if plan_id=='axis_controls' else ['all existing coordinates'],
            'protected_objects':['Protected_Sentinel','Interpolation_H','Interpolation_V','Interpolation_L','Interpolation_Sharp'],
            'max_new_faces':257,'review_required':True}
