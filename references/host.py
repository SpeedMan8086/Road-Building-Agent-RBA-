"""Fixed geo adapter over the accepted ENG-004 transaction engine."""
from pathlib import Path
import sys
from bridge.contracts import LabError,bounded_json,bounded_hash,reject_links
from mutation import host as engine
from mutation.contracts import LIMITS,revision
from references.store import Store
from references.contracts import ReferenceRequest
from references.validation import qualify_source,validate

ROOT=Path(__file__).resolve().parents[1]
REQUEST_TYPE=ReferenceRequest


def verify_code():
    from geo.host import verify_code as prior_code
    base=prior_code();pins=bounded_json(ROOT/'references/script_pins.json',65536)
    expected={p.relative_to(ROOT).as_posix() for p in (ROOT/'references').rglob('*.py')}
    expected.update('references/fixtures/'+name for name in ('controls.json','ORACLE.md','survey.csv','levels.csv','west.xml','east.xml'))
    expected.add('scripts/check_references.py')
    if set(pins)!=expected:raise LabError('Incomplete geo pins')
    for name,digest in pins.items():
        if bounded_hash(ROOT/name,512*1024)!=digest:raise LabError('Geo script/specification integrity mismatch')
    return {**base,**pins}


def stage(root,kind,job=None,source=None,baseline=None,timeout=60):
    verify_code()
    if kind not in ('mutate','inspect','corrupt'):raise LabError('Unsupported fixed geo stage')
    p=engine.stage(root,'references_'+kind,job,source,baseline,timeout)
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
    from geo.host import prepare as prepare_source
    verify_code()
    return prepare_source(parent)


def inputs(root,fixture):
    from geo.host import inputs as source_inputs
    _,record,source,before=source_inputs(root,fixture)
    return Store(root/'authority'),record,source,before


def execute(root,request):return engine._execute(root,request,_adapter=sys.modules[__name__])
def recover(root):return engine.recover(root,_adapter=sys.modules[__name__])
