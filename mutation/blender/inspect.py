"""Independent fresh-process source/candidate/recovery verifier."""
from pathlib import Path
import sys,os
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,open_input,write
from mutation.blender.snapshot import capture
from mutation.validation import qualify_source,validate
from bridge.contracts import bounded_json,bounded_hash,LabError
from mutation.contracts import revision
root,data=job()
open_input(root,data)
s=capture()
if data['mode']=='source':
    result=qualify_source(s,data['fixture_id']=='guard001')
else:
    baseline=bounded_json(root/'baseline.json',2*1024*1024)
    if revision(baseline)!=data['baseline_revision']: raise LabError('Baseline identity mismatch')
    result=validate(baseline,s,changed=data['mode']=='candidate')
write(root,'snapshot.json',s)
write(root,'validation.json',{**result,'pid':os.getpid(),'input_sha256':bounded_hash(root/'input.blend',16*1024*1024)})
if result['status']!='passed': raise LabError('Independent rejection: '+str(result['errors']))
