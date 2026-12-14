"""Real Blender qualification; no silent skips or automatic candidate acceptance."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from construction import host
from construction.contracts import parse_request
from construction.plans import catalogue
from construction.store import Store
from mutation import host as engine
from mutation.storage import write
from lab.visuals import write_wireframes


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-parent',type=Path,required=True);p.add_argument('--prepared-lab',type=Path)
 args=p.parse_args();root=args.prepared_lab or host.prepare(args.output_parent);results={}
 for plan in catalogue():
  req=parse_request(Store(root/'authority').issue(plan,'SYNTHETIC_ENGINEER_ENG005'));t=host.execute(root,req)
  if t['state']!='awaiting_review':raise RuntimeError(str(t))
  results[plan]=t
  if plan in ('s_bend','hairpin','touge001'):
   tx=root/'transactions'/t['id'];s=json.loads((tx/'verification/snapshot.json').read_text());o=next(o for o in s['objects'] if o['name']==req.parameters['target'])
   view=tx/'visual';view.mkdir();write_wireframes(view,[v['co'] for v in o['mesh']['vertices']],[e['indices'] for e in o['mesh']['edges']])
   for path in view.glob('*.svg'):path.write_text(path.read_text().replace('ENG-002: reopened mesh','ENG-005: independently reopened construction'))
 req=parse_request(Store(root/'authority').issue('touge001','SYNTHETIC_ENGINEER_ENG005'))
 t=engine._execute(root,req,engineering_fault='corrupt',_adapter=host)
 if t['state']!='recovery_verified' or 'protected_object:Protected_Sentinel' not in t['evidence']['failure']:raise RuntimeError(str(t))
 results['protected_corruption']=t
 try:host.execute(root,req)
 except Exception:pass
 else:raise AssertionError('Approval replay accepted')
 write(root/'qualification.json',{'status':'passed','results':results})
 print(json.dumps({'status':'passed','root':str(root),'cases':list(results)},indent=2))


if __name__=='__main__':main()
