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
from references import host
from references.contracts import parse_request
from references.plans import CASES
from references.store import Store
from references.qualification import numerical


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-parent',type=Path,required=True)
    root=host.prepare(parser.parse_args().output_parent)
    print(root,flush=True)
    from references.intake import LAB
    denials={}
    for case,op in [('outside','derive'),('b','redistribute')]:
        try:
            LAB.authorize('survey.csv',case,op,LAB.processing)
        except LabError as exc:
            denials[case+'/'+op]=str(exc)
        else:
            raise LabError('Expected reference denial')
    write(root/"numerical.json",numerical())
    results={}
    for plan in [*CASES,'corruption']:
        negative=plan=='corruption'
        request=parse_request(Store(root/'authority').issue('irregular' if negative else plan,'SYNTHETIC_ENGINEER_ENG009'))
        receipt=root/('receipt-'+plan+'.json')
        write(receipt,request.admission)
        if json.loads(receipt.read_text())!=request.admission:
            raise LabError('Persisted receipt mismatch')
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
                path.write_text(path.read_text().replace('ENG-006','ENG-009'))
        from references.intake import verify_admission
        verify_admission(request.parameters['case'],json.loads(receipt.read_text()),request.receipt_sha256)
        results[plan]=t
    try:
        host.execute(root,request)
    except LabError:
        pass
    else:
        raise LabError('Replay accepted')
    write(root/'qualification.json',dict(results=results,replay='denied',reference_denials=denials))


if __name__=='__main__':
    main()
