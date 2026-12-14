"""Actual ENG-006 Blender execution, reopening and protected recovery qualification."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from boundary import host
from boundary.contracts import parse_request
from boundary.plans import catalogue
from boundary.store import Store
from mutation import host as engine
from mutation.storage import write
from lab.visuals import write_wireframes
from bridge.contracts import LabError
from boundary.visuals import evidence_views
from boundary.qualification import negative_cases


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-parent',type=Path,required=True);p.add_argument('--prepared-lab',type=Path)
    args=p.parse_args();root=args.prepared_lab or host.prepare(args.output_parent);results={}
    for plan in catalogue():
        req=parse_request(Store(root/'authority').issue(plan,'SYNTHETIC_ENGINEER_ENG006'));t=host.execute(root,req)
        if t['state']!='awaiting_review':raise RuntimeError(str(t))
        results[plan]=t
        if plan!='axis_controls':
            tx=root/'transactions'/t['id'];snap=json.loads((tx/'verification/snapshot.json').read_text());obj=next(o for o in snap['objects'] if o['name']==req.parameters['target'])
            view=tx/'visual';view.mkdir();write_wireframes(view,[v['co'] for v in obj['mesh']['vertices']],[e['indices'] for e in obj['mesh']['edges']])
            evidence_views(view,snap,req.parameters)
            for f in view.glob('*.svg'):f.write_text(f.read_text().replace('ENG-002: reopened mesh','ENG-006: reopened boundary candidate'))
    req=parse_request(Store(root/'authority').issue('continuation','SYNTHETIC_ENGINEER_ENG006'))
    t=engine._execute(root,req,engineering_fault='corrupt',_adapter=host)
    if t['state']!='recovery_verified' or 'protected_object:Protected_Sentinel' not in t['evidence']['failure']:raise RuntimeError(str(t))
    results['protected_corruption']=t
    try:host.execute(root,req)
    except LabError:pass
    else:raise AssertionError('Approval replay accepted')
    negatives=negative_cases();write(root/'negative_inputs.json',negatives)
    write(root/'qualification.json',{'status':'passed','results':results,'preflight_negatives':negatives})
    print(json.dumps({'status':'passed','root':str(root),'cases':list(results)},indent=2))

if __name__=='__main__':main()
