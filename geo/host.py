"""Fixed geo adapter over the accepted ENG-004 transaction engine."""
from pathlib import Path
import sys,tempfile
from bridge.contracts import LabError,bounded_json,bounded_hash,reject_links
from mutation import host as engine
from mutation.contracts import LIMITS,revision
from mutation.storage import copy,write
from geo.store import Store
from geo.contracts import GeoRequest
from geo.validation import qualify_source,validate

ROOT=Path(__file__).resolve().parents[1]
REQUEST_TYPE=GeoRequest


def verify_code():
    from products.host import verify_code as prior_code
    base=prior_code();pins=bounded_json(ROOT/'geo/script_pins.json',65536)
    expected={p.relative_to(ROOT).as_posix() for p in (ROOT/'geo').rglob('*.py')}
    expected.update(('geo/fixtures/ORACLE.md','geo/fixtures/survey.json','geo/fixtures/levels.json','geo/fixtures/raster.json','scripts/check_geo.py'))
    if set(pins)!=expected:raise LabError('Incomplete geo pins')
    for name,digest in pins.items():
        if bounded_hash(ROOT/name,512*1024)!=digest:raise LabError('Geo script/specification integrity mismatch')
    return {**base,**pins}


def stage(root,kind,job=None,source=None,baseline=None,timeout=60):
    verify_code()
    if kind not in ('source','mutate','inspect','corrupt'):raise LabError('Unsupported fixed geo stage')
    p=engine.stage(root,'geo_'+kind,job,source,baseline,timeout)
    verify_code();return p


def inspect(root,source,fixture,mode='source',baseline=None,*,request=None):
    job={'input_sha256':engine.digest(source),'fixture_id':fixture,'mode':mode}
    if baseline is not None:job['baseline_revision']=revision(baseline)
    if request is not None:job['request']=request.data()
    proc=stage(root,'inspect',job,source,baseline)
    if proc['failure']:raise LabError('Bounded geo inspection failure')
    result=bounded_json(root/'validation.json',LIMITS['report_bytes']);snapshot=bounded_json(root/'snapshot.json',LIMITS['report_bytes'])
    expected=qualify_source(snapshot) if mode=='source' else validate(baseline,snapshot,request)
    if (set(result)!=set(expected)|{'pid','input_sha256'} or result['pid']!=proc['pid'] or result['input_sha256']!=job['input_sha256']
            or any(result[k]!=v for k,v in expected.items()) or proc['returncode']!=(0 if result['status']=='passed' else 17)):
        raise LabError('Contradictory geo verification result')
    return result,snapshot


def prepare(parent):
    verify_code();parent=reject_links(Path(parent));root=Path(tempfile.mkdtemp(prefix='eng008-',dir=parent))
    for name in ('sources','preparation','transactions'):(root/name).mkdir()
    store=Store.create(root/'authority')
    p=engine.stage(root/'preparation/probe','probe')
    if p['returncode']!=0 or p['failure']:raise LabError('Contained Blender probe failed')
    from lab.runner import validate_probe
    write(root/'preparation/blender.json',validate_probe(p['stdout'],bounded_json(ROOT/'lab/manifest.json',65536),stderr=p['stderr']))
    p=stage(root/'preparation/create','source',{})
    if p['returncode']!=0 or p['failure']:raise LabError('Geo source creation failed')
    source=root/'sources/geo001.blend';candidate=root/'preparation/create/candidate.blend'
    copy(candidate,source,engine.digest(candidate))
    result,snapshot=inspect(root/'preparation/inspect',source,'geo001')
    if result['status']!='passed':raise LabError('Source oracle rejected')
    write(root/'sources/geo001.json',snapshot)
    store.register('geo001',{'sha256':engine.digest(source),'revision':revision(snapshot),'snapshot_sha256':engine.digest(root/'sources/geo001.json')})
    return root


def inputs(root,fixture):
    if fixture!='geo001':raise LabError('Unknown geo fixture')
    store=Store(root/'authority');record=store.read('fixture',fixture);source=root/'sources'/f'{fixture}.blend';snap=root/'sources'/f'{fixture}.json'
    if engine.digest(source)!=record['sha256'] or engine.digest(snap)!=record['snapshot_sha256']:raise LabError('CRITICAL geo source/snapshot tampering')
    before=bounded_json(snap,LIMITS['report_bytes'])
    if revision(before)!=record['revision']:raise LabError('Wrong geo semantic revision')
    return store,record,source,before


def execute(root,request):return engine._execute(root,request,_adapter=sys.modules[__name__])
def recover(root):return engine.recover(root,_adapter=sys.modules[__name__])
