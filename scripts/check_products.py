"""Trusted synthetic operator only. No caller-selected inputs or recipes."""
from pathlib import Path
import argparse,sys,json,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from products import host
from products.plans import PROFILES,VIS,PHY
from products.validation import validate,qualify_source
from copy import deepcopy
from products.contracts import parse_request
from products.store import Store
from mutation import host as engine
from mutation.storage import write,copy
from mutation.contracts import revision
from bridge.contracts import LabError

def stage_revision(parent,previous,plan):
    prior=Store(previous/'authority').read('transaction',plan)
    allowed={'control':['appearance','stale'],'stale':['rebuild']}[prior['request']['plan_id']]
    if prior['state']!='awaiting_review':raise LabError('Unvalidated input')
    tx=previous/'transactions'/plan
    root=Path(tempfile.mkdtemp(prefix='revision-',dir=parent))
    for name in ('sources','transactions'):(root/name).mkdir()
    store=Store.create(root/'authority')
    digest=prior['evidence']['candidate_sha256']
    source=root/'sources/products001.blend'
    copy(tx/'worker/candidate.blend',source,digest)
    snap=json.loads((tx/'verification/snapshot.json').read_text())
    rev=revision(snap)
    if rev!=prior['evidence']['validation']['after_revision']:raise LabError('Revision mismatch')
    path=root/'sources/products001.json'
    write(path,snap)
    store.register('products001',dict(allowed=allowed,sha256=digest,revision=rev,snapshot_sha256=engine.digest(path)))
    return root


def negative_snapshots(root,record):
    """Host-side fault injections on copies of real reopened arrays."""
    source=json.loads((root/'sources/products001.json').read_text())
    path=root/'transactions'/record['id']/'verification/snapshot.json'
    original=json.loads(path.read_text())
    req=parse_request(record['request'])
    failures={}
    for case in ('mirror','material','shared','seam','offset','alias','revision','transform','topology'):
        doc=deepcopy(original)
        roads=doc['roads']
        vis,phy=roads[VIS[0]],roads[PHY[0]]
        if case=='mirror':vis['uv']['RoadUV'][0][0]=1
        if case=='material':vis['indices'][0]=1
        if case=='shared':doc['material_users']['Protected']+=1
        if case=='seam':roads[VIS[5]]['v'][0][2]+=.1
        if case=='alias':phy['mesh']=vis['mesh']
        if case=='transform':vis['world'][2][3]=2
        if case=='topology':phy['edges'].pop()
        if case in ('revision','offset'):
            ledger=json.loads(phy['custom']['ledger'])
            if case=='offset':ledger['pre_subdivision']['v'][0][2]=0
            else:ledger['source']='0'*64
            phy['custom']['ledger']=json.dumps(ledger)
        errors=validate(source,doc,req)['errors']
        if not errors:raise LabError('Fault missed '+case)
        failures[case]=errors
    visual=source['roads'][VIS[2]]
    data=json.loads(visual['custom']['survey'])
    data['candidate_status']='provisional'
    visual['custom']['survey']=json.dumps(data)
    try:qualify_source(source)
    except LabError as exc:failures['provisional']=[str(exc)]
    else:raise LabError('Provisional input accepted')
    write(root/'snapshot_negatives.json',failures)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output-parent',type=Path,required=True)
    root=host.prepare(parser.parse_args().output_parent)
    print(root,flush=True)
    results={}
    def run(lab,key,fault=False):
        req=parse_request(Store(lab/'authority').issue(key,'SYNTHETIC_ENGINEER_ENG007'))
        t=engine._execute(lab,req,engineering_fault='corrupt' if fault else None,_adapter=host)
        print(key,t['state'],t['id'],t['evidence'].get('failure'),flush=True)
        if fault:
            if t['state']!='recovery_verified' or 'protected sentinel' not in t['evidence']['failure']:raise LabError('Fault qualification')
            try:host.execute(lab,req)
            except LabError:pass
            else:raise LabError('Replay accepted')
        elif t['state']!='awaiting_review':raise LabError('Transaction failed')
        results['corrupt' if fault else key]=dict(lab=str(lab.relative_to(root)),record=t)
        return t['id']
    for key in PROFILES:run(root,key)
    negative_snapshots(root,results['control']['record'])
    lab=stage_revision(root,root,results['control']['record']['id'])
    run(lab,'appearance')
    stale=run(lab,'stale')
    run(stage_revision(root,lab,stale),'rebuild')
    run(root,'control',True)
    if not all(results['simple2']['record']['evidence']['validation']['metrics'][n]['surface']['eligible'] for n in VIS[:2]):
        raise LabError('Mandatory planar comparison')
    write(root/'qualification.json',results)

if __name__=='__main__':main()
