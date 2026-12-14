"""Bounded synthetic qualification plans, explicitly issued by the trusted operator."""
import json,math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def catalogue():
    spec=json.loads((ROOT/'construction/fixtures/specification.json').read_text())
    primitives={
        'Seed':{'origin':[0.,0.,0.],'heading':0.,'width':6.,'length':4.},
        'Rotated':{'origin':[10.,20.,2.],'heading':math.pi/2,'width':4.,'length':3.},
        'Extension':{'origin':[0.,0.,0.],'heading':0.,'width':6.,'length':4.,'extensions':[
            {'displacement':[5.,0.,.5],'width':6.,'heading':0.},
            {'displacement':[4.,2.,.5],'width':6.,'heading':math.atan2(2,4)}]},
        'EdgeAnchored':{'origin':[1.5,2.,0.],'heading':-math.atan2(3,4),'width':5.,'length':4.,
                        'edit':{'metric':'3d','target':10.,'anchor':'right','mode':'keep_bank','locked':['z']}},
        'EdgeMidpoint':{'origin':[1.5,2.,0.],'heading':-math.atan2(3,4),'width':5.,'length':4.,
                        'edit':{'metric':'3d','target':10.,'anchor':'midpoint','mode':'keep_bank','locked':['z']}},
    }
    for name,mode,anchor in [('WidthLock','lock_z','midpoint'),('WidthBank','keep_bank','midpoint'),('WidthAnchor','lock_z','left')]:
        primitives[name]={'origin':[0.,0.,0.],'heading':0.,'width':6.,'length':4.,'initial_bank':math.atan(.1),
                          'edit':{'metric':'horizontal','target':8.,'anchor':anchor,'mode':mode,'locked':['x']+(['z'] if mode=='lock_z' else [])}}
    for name,b in [('BankPositive',math.atan(.1)),('BankNegative',-math.atan(.1)),('BankZero',0.)]:
        primitives[name]={'origin':[0.,0.,2.],'heading':0.,'width':6.,'length':4.,'bank':b}
    result={'primitives':{'primitive_objects':primitives},
            'interpolation':{'targets':{'Interpolation_H':{'mode':'horizontal','method':'cubic','sharp':[]},
                                        'Interpolation_V':{'mode':'vertical','method':'cubic','sharp':[]},
                                        'Interpolation_L':{'mode':'horizontal','method':'linear','sharp':[]},
                                        'Interpolation_Sharp':{'mode':'vertical','method':'cubic','sharp':[1]}},
                             'parameters':[0.,2.,5.,9.],'anchors':[0,1,3]}}
    for name,segments in spec['shapes'].items():
        result[name]={'segments':segments,'sampling':spec['sampling'],'uniform_spacing':spec['uniform_spacing'],
                      'target':'Protected_Road' if name=='touge001' else 'Constructed_Road',
                      'append_existing':name=='touge001','origin':[0.,0.],'heading':0.}
    return result


def scope(plan_id):
    plan=catalogue()[plan_id]
    if plan_id=='primitives':return {'create_objects':sorted(plan['primitive_objects']),'edit_objects':[],
                                     'vertices':[],'terminal_edge':[],'locked_axes':[], 'protected_objects':['*existing*'], 'max_new_faces':32}
    if plan_id=='interpolation':return {'create_objects':[],'edit_objects':sorted(plan['targets']),
                                        'vertices':[4,5],'terminal_edge':[],'locked_axes':['Z in horizontal','XY in vertical'],
                                        'protected_objects':['Protected_Road','Protected_Sentinel'], 'max_new_faces':0}
    return {'create_objects':[] if plan_id=='touge001' else ['Constructed_Road'],
            'edit_objects':['Protected_Road'] if plan_id=='touge001' else [],'vertices':[],
            'terminal_edge':[2,3] if plan_id=='touge001' else [],'locked_axes':['all existing coordinates'],
            'protected_objects':['Protected_Sentinel','Interpolation_H','Interpolation_V','Interpolation_L','Interpolation_Sharp'],
            'max_new_faces':256}
