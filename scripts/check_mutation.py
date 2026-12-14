"""Explicit real Blender qualification plus labelled host fault injection."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from mutation.host import prepare,execute,_execute,recover,digest
from mutation.store import Store
from mutation.contracts import parse_request
from mutation.storage import write
from lab.visuals import write_wireframes


def request(root,fixture):
    return parse_request(Store(root/'authority').issue(fixture,'SYNTHETIC_ENGINEER_ENG004'))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-parent',type=Path,required=True)
    p.add_argument('--prepared-lab',type=Path)
    a=p.parse_args();root=a.prepared_lab or prepare(a.output_parent)
    results={}
    for fixture in ('road001','guard001'):
        result=execute(root,request(root,fixture))
        assert result['state']=='awaiting_review',result
        results[fixture]=result
        tx=root/'transactions'/result['id']
        snap=json.loads((tx/'verification/snapshot.json').read_text())
        road=next(o for o in snap['objects'] if o['name']=='RBA_LAB_Road_001')
        visual=tx/'visual';visual.mkdir()
        write_wireframes(visual,[v['co'] for v in road['mesh']['vertices']],[e['indices'] for e in road['mesh']['edges']])
        for svg in visual.glob('*.svg'):
            svg.write_text(svg.read_text().replace('ENG-002: reopened mesh','ENG-004: independently reopened candidate'))
    for fault in ('corrupt','interrupted'):
        result=_execute(root,request(root,'guard001'),engineering_fault=fault)
        assert result['state']=='recovery_verified',result
        tx=root/'transactions'/result['id']
        proc=json.loads((tx/'worker/process.json').read_text())
        if fault=='corrupt':
            v=json.loads((tx/'verification/validation.json').read_text())
            assert 'protected_stored_semantics' in v['errors'],v
            assert json.loads((tx/'verification/process.json').read_text())['returncode']==17
        else:
            assert proc['failure']=='timeout' and 'ENG004_CANDIDATE_SAVED_WAITING' in proc['stdout'],proc
        results[fault]=result
    # Real process exit after durable states; timing point is deliberately host-injected.
    for fault in ('after_checkpoint','after_candidate','before_review'):
        req=request(root,'road001');path=root/f'{fault}_request.json';write(path,req.data())
        code="from pathlib import Path; from mutation.host import _execute; from mutation.contracts import parse_request; import json; _execute(Path(__import__('sys').argv[1]),parse_request(json.loads(Path(__import__('sys').argv[2]).read_text())),engineering_fault=__import__('sys').argv[3])"
        proc=subprocess.run([sys.executable,'-c',code,str(root),str(path),fault],cwd=ROOT,capture_output=True,text=True,timeout=90)
        assert proc.returncode==86,(proc.returncode,proc.stderr)
        unfinished=Store(root/'authority').unfinished();assert len(unfinished)==1,unfinished
        # A new OS process recovers using only durable files/journal.
        recovered=subprocess.run([sys.executable,str(ROOT/'scripts/mutation_lab.py'),'recover','--lab',str(root)],
                                 cwd=ROOT,capture_output=True,text=True,timeout=90)
        assert recovered.returncode==0,recovered.stderr
        record=Store(root/'authority').read('transaction',unfinished[0]['id'])
        assert record['state']=='recovery_verified',record
        try:execute(root,req)
        except Exception:pass
        else:raise AssertionError('Consumed approval replayed after restart')
        results[fault]={'host_exit':86,'fault_type':'host timing injection; actual Blender where stage reached',
                        'transaction':record}
    write(root/'qualification.json',{'status':'passed','results':results})
    print(json.dumps({'status':'passed','root':str(root),'cases':list(results)},indent=2))


if __name__=='__main__':main()
