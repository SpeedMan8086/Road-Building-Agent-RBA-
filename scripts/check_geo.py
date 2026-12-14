"""Fixed Cloud qualification. Never accepts reference paths or operation names."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge.contracts import LabError
from mutation import host as engine
from mutation.storage import write
from boundary.visuals import evidence_views
from geo import host
from geo.contracts import parse_request
from geo.plans import CASES
from geo.store import Store
from geo.qualification import numerical


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-parent',type=Path,required=True)
    root=host.prepare(parser.parse_args().output_parent)
    print(root,flush=True)
    write(root/"numerical.json",numerical())
    results={}
    for plan in [*CASES,'corruption']:
        negative=plan=='corruption'
        request=parse_request(Store(root/'authority').issue('irregular' if negative else plan,'SYNTHETIC_ENGINEER_ENG008'))
        if negative:
            t=engine._execute(root,request,engineering_fault='corrupt',_adapter=host)
        else:
            t=host.execute(root,request)
        print(plan,t['state'],flush=True)
        tx=root/'transactions'/t['id']
        if negative:
            if (t['state']!='recovery_verified' or
                json.loads((tx/'verification/validation.json').read_text())['errors']!=['protected_object:Protected_Sentinel']):
                raise LabError('Corruption recovery failed')
        else:
            if t['state']!='awaiting_review':
                raise LabError(t['evidence'].get('failure'))
            snap=json.loads((tx/'verification/snapshot.json').read_text())
            view=tx/'visual'
            view.mkdir()
            evidence_views(view,snap,request.parameters)
            for path in view.glob('*.svg'):
                path.write_text(path.read_text().replace('ENG-006','ENG-008'))
        results[plan]=t
    try:
        host.execute(root,request)
    except LabError:
        pass
    else:
        raise LabError('Replay accepted')
    write(root/'qualification.json',dict(results=results,replay='denied'))


if __name__=='__main__':
    main()
