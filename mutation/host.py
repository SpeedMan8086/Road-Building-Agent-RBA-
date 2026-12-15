"""Trusted engineering orchestration; no production tool registration."""
import os
from pathlib import Path
import sys
import tempfile

from bridge.contracts import LabError,bounded_json,bounded_hash,reject_links
from bridge.host import verify_scripts as verify_bridge
from bridge.process import bounded_process
from lab.runner import controlled_environment,check_executable,validate_probe,run_lab
from lab.contracts import read_json
from rba.doctrine import load_doctrine
from mutation.contracts import LIMITS,MutationRequest,revision,parse_request,identifier
from mutation.store import Store,exclusive_lock
from mutation.storage import copy,write,check_storage
from mutation.validation import validate,qualify_source

ROOT=Path(__file__).resolve().parents[1]


def verify_code():
    load_doctrine(ROOT);verify_bridge()
    pins=read_json(ROOT/'mutation/script_pins.json')
    expected={p.relative_to(ROOT).as_posix() for p in (ROOT/'mutation').rglob('*.py')}
    expected.update(('mutation/fixtures/span_expected.json','lab/fixtures/road001.json',
                     'lab/manifest.json','lab/contracts.py','lab/runner.py','lab/visuals.py',
                     'scripts/mutation_lab.py','scripts/check_mutation.py'))
    if set(pins)!=expected:raise LabError('Incomplete mutation code pins')
    for p,digest in pins.items():
        if bounded_hash(ROOT/p,512*1024)!=digest:raise LabError('Mutation code integrity mismatch')
    return pins


def digest(path):return bounded_hash(path,LIMITS['input_bytes'])


def stage(root,kind,job=None,source=None,baseline=None,timeout=60):
    """Fixed internal stage; never selected by mutation requests."""
    verify_code()
    manifest=read_json(ROOT/'lab/manifest.json')
    check_executable(Path('/usr/bin/blender'),manifest)
    root=reject_links(Path(root));root.mkdir(mode=0o700)
    if job is not None:write(root/'job.json',job)
    if source is not None:copy(source,root/'input.blend',job['input_sha256'])
    if baseline is not None:write(root/'baseline.json',baseline)
    env=controlled_environment(root)
    if kind.startswith('products_'):
        env.update(MALLOC_ARENA_MAX='2',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    env['PYTHONDONTWRITEBYTECODE']='1'
    cmd=[sys.executable,str(ROOT/'mutation/containment.py'),kind,str(root)]
    process=bounded_process(cmd,cwd=root,env=env,timeout=timeout,output_limit=LIMITS['output_bytes'],
                            storage_root=root,storage_limit=LIMITS['workspace_bytes'],
                            report_path=root/'validation.json',report_limit=LIMITS['report_bytes'])
    write(root/'process.json',process)
    check_storage(root)
    if source is not None and (digest(source)!=job['input_sha256'] or digest(root/'input.blend')!=job['input_sha256']):
        raise LabError('CRITICAL stage source/copy changed')
    verify_code()
    return process


def inspect(root,source,fixture,mode='source',baseline=None,*,request=None):
    job={'input_sha256':digest(source),'fixture_id':fixture,'mode':mode}
    if baseline is not None:job['baseline_revision']=revision(baseline)
    proc=stage(root,'inspect',job,source,baseline)
    if proc['failure']:raise LabError('Bounded independent inspection failure')
    result=bounded_json(root/'validation.json',LIMITS['report_bytes'])
    snapshot=bounded_json(root/'snapshot.json',LIMITS['report_bytes'])
    recomputed=qualify_source(snapshot,fixture=='guard001') if mode=='source' else validate(baseline,snapshot,changed=mode=='candidate')
    if (set(result)!=set(recomputed)|{'pid','input_sha256'} or result['pid']!=proc['pid']
            or result['input_sha256']!=job['input_sha256'] or any(result[k]!=v for k,v in recomputed.items())
            or proc['returncode']!=(0 if result['status']=='passed' else 17)):
        raise LabError('Malformed/contradictory independent result')
    return result,snapshot


def contained_identity(process):
    """Require the exact first line from the pinned Linux wrapper, then the direct probe."""
    prefix = "ENG004_CONTAINMENT=seccomp_network_and_group_denial,rlimit_fsize_cpu_as_core\n"
    stdout = process.get("stdout")
    if (type(process.get("returncode")) is not int or process["returncode"] != 0
            or process.get("failure", True) is not None
            or type(stdout) is not str or len(stdout) > 65536
            or len(stdout.encode("utf-8")) > 65536 or not stdout.startswith(prefix)):
        raise LabError("Missing containment status or failed probe")
    identity = validate_probe(stdout[len(prefix):], read_json(ROOT / "lab/manifest.json", 65536),
                              stderr=process.get("stderr"))
    if identity["platform"] != "Linux":
        raise LabError("Unexpected containment platform")
    return identity


def prepare(parent):
    verify_code()
    parent=reject_links(Path(parent))
    root=Path(tempfile.mkdtemp(prefix='eng004-',dir=parent))
    (root/'sources').mkdir();(root/'transactions').mkdir();(root/'preparation').mkdir()
    store=Store.create(root/'authority')
    probe=stage(root/'preparation/probe','probe')
    write(root/'preparation/blender.json',contained_identity(probe))
    original=run_lab(Path('/usr/bin/blender'),root/'preparation')
    road=Path(original['workspace'])/'road001.blend'
    copy(road,root/'sources/road001.blend',digest(road))
    p=stage(root/'preparation/guard','create_guard',{'input_sha256':digest(road)},road)
    if p['returncode']!=0 or p['failure']:raise LabError('Guard creation failed')
    g=root/'preparation/guard/candidate.blend'
    copy(g,root/'sources/guard001.blend',digest(g))
    for fixture in ('road001','guard001'):
        source=root/'sources'/f'{fixture}.blend'
        result,snapshot=inspect(root/'preparation'/f'{fixture}-inspection',source,fixture)
        if result['status']!='passed':raise LabError('Source qualification failed')
        write(root/'sources'/f'{fixture}.json',snapshot)
        store.register(fixture,{'sha256':digest(source),'revision':revision(snapshot),
                                'snapshot_sha256':digest(root/'sources'/f'{fixture}.json')})
    return root


def inputs(root,fixture):
    store=Store(root/'authority');record=store.read('fixture',fixture)
    source=root/'sources'/f'{fixture}.blend'
    snap=root/'sources'/f'{fixture}.json'
    if digest(source)!=record['sha256'] or digest(snap)!=record['snapshot_sha256']:
        raise LabError('CRITICAL source/snapshot tampering')
    before=bounded_json(snap,LIMITS['report_bytes'])
    if revision(before)!=record['revision']:raise LabError('Revision mismatch')
    return store,record,source,before


def execute(root,request):
    return _execute(root,request)


def _execute(root,request,*,engineering_fault=None,_adapter=None):
    """Fault selection is private qualification-only, never a request or CLI field."""
    if engineering_fault not in (None,'corrupt','interrupted','after_checkpoint','after_candidate','before_review'):
        raise LabError('Unknown engineering fault')
    adapter=_adapter or sys.modules[__name__]
    root=reject_links(Path(root));adapter.verify_code()
    if type(request) is not getattr(adapter,"REQUEST_TYPE",MutationRequest):raise LabError('Typed request required')
    request.checked()
    with exclusive_lock(root/'authority'):
        store,record,source,before=adapter.inputs(root,request.fixture_id)
        ident=store.claim(request)
        tx=root/'transactions'/ident;tx.mkdir(mode=0o700)
        write(tx/'request.json',request.data())
        write(tx/'code_pins.json',adapter.verify_code())
        try:
            copy(source,tx/'checkpoint.blend',record['sha256'])
            store.transition(ident,'checkpoint_verified',source_sha256=record['sha256'],checkpoint_sha256=digest(tx/'checkpoint.blend'))
            if engineering_fault=='after_checkpoint':os._exit(86)
            store.active(ident)
            store.transition(ident,'executing')
            kind=engineering_fault if engineering_fault in ('corrupt','interrupted') else 'mutate'
            proc=adapter.stage(tx/'worker',kind,{'input_sha256':record['sha256'],'request':request.data()},tx/'checkpoint.blend',
                       timeout=5 if engineering_fault=='interrupted' else LIMITS['timeout_seconds'])
            check_storage(tx)
            adapter.inputs(root,request.fixture_id)
            if digest(tx/'checkpoint.blend')!=record['sha256']:raise LabError('CRITICAL checkpoint tampered')
            if proc['failure'] or proc['returncode']!=0:raise LabError('Mutation worker failed: '+str(proc['failure']))
            candidate=tx/'worker/candidate.blend'
            candidate_hash=digest(candidate)
            store.transition(ident,'candidate_saved',candidate_sha256=candidate_hash,worker_pid=proc['pid'])
            if engineering_fault=='after_candidate':os._exit(86)
            store.active(ident)
            result,snapshot=adapter.inspect(tx/'verification',candidate,request.fixture_id,'candidate',before,**({'request':request} if hasattr(adapter,'REQUEST_TYPE') else {}))
            if digest(candidate)!=candidate_hash:raise LabError('Candidate tampered during verification')
            if result['status']!='passed':raise LabError('Independent validator rejected: '+str(result['errors']))
            store.transition(ident,'independently_validated',validation=result)
            if engineering_fault=='before_review':os._exit(86)
            store.active(ident)
            adapter.inputs(root,request.fixture_id)
            if digest(tx/'checkpoint.blend')!=record['sha256']:raise LabError('Checkpoint changed')
            check_storage(tx);adapter.verify_code()
            if digest(candidate)!=candidate_hash:raise LabError('Candidate changed before review state')
            store.transition(ident,'awaiting_review',candidate_sha256=candidate_hash)
        except Exception as exc:
            store.transition(ident,'failed',failure=str(exc))
            _recover(root,ident,_adapter=adapter)
        return store.read('transaction',ident)


def _recover(root,ident,*,_adapter=None):
    adapter=_adapter or sys.modules[__name__]
    store=adapter.Store(root/'authority');t=store.read('transaction',identifier(ident))
    if t['state'] in ('awaiting_review','recovery_verified','blocked'):raise LabError('No automatic promotion/recovery of terminal transaction')
    if t['state']!='failed':store.transition(ident,'failed',failure='Interrupted transaction recovered by new host process')
    tx=root/'transactions'/ident
    try:
        _,record,source,before=adapter.inputs(root,t['request']['fixture_id'])
        checkpoint=tx/'checkpoint.blend'
        if digest(checkpoint)!=record['sha256']:raise LabError('CRITICAL checkpoint mismatch; recovery blocked')
        # Keep interrupted/failed candidate in-place as quarantined evidence, never active.
        candidate=tx/'worker/candidate.blend'
        candidate_hash=digest(candidate) if candidate.exists() else None
        # Unique attempts preserve interrupted recovery output rather than overwriting it.
        r=Path(tempfile.mkdtemp(prefix='recovery-',dir=tx))
        copy(checkpoint,r/'recovered.blend',record['sha256'])
        result,snapshot=adapter.inspect(r/'verification',r/'recovered.blend',t['request']['fixture_id'],'recovery',before,**({'request':None} if hasattr(adapter,'REQUEST_TYPE') else {}))
        if result['status']!='passed' or snapshot!=before:raise LabError('Recovery semantic verification failed')
        adapter.inputs(root,t['request']['fixture_id'])
        if digest(checkpoint)!=record['sha256'] or digest(r/'recovered.blend')!=record['sha256']:
            raise LabError('Recovery integrity mismatch')
        if candidate.exists() and digest(candidate)!=candidate_hash:raise LabError('Quarantined candidate changed')
        check_storage(tx);adapter.verify_code()
        store.transition(ident,'recovery_verified',recovered_sha256=digest(r/'recovered.blend'),
                         recovered_revision=revision(snapshot),recovery_path=str(r.relative_to(root)),
                         quarantined_candidate_sha256=candidate_hash,recovery_validation=result)
    except Exception as exc:
        store.transition(ident,'blocked',recovery_failure=str(exc))
    return store.read('transaction',ident)


def recover(root,*,_adapter=None):
    adapter=_adapter or sys.modules[__name__]
    root=reject_links(Path(root));adapter.verify_code()
    with exclusive_lock(root/'authority'):
        store=adapter.Store(root/'authority')
        return [_recover(root,t['id'],_adapter=adapter) for t in store.unfinished()]
