"""Fresh-process geometry verifier, independent of construction algorithms."""
from pathlib import Path
import sys,os,json
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,open_input,write
from mutation.blender.snapshot import capture
from bridge.contracts import bounded_json,LabError
from mutation.contracts import revision
from construction.contracts import parse_request
from construction.validation import qualify_source,validate
root,data=job();open_input(root,data);snapshot=json.loads(json.dumps(capture(construction=True),sort_keys=True,allow_nan=False))
if data['mode']=='source':
 if sys.platform=='linux':
  import bpy
  from construction.blender.cloud_source import retention
  retention(bpy,creating=False)
 result=qualify_source(snapshot)
else:
 before=bounded_json(root/'baseline.json',2*1024*1024)
 if revision(before)!=data['baseline_revision']:raise LabError('Baseline revision mismatch')
 result=validate(before,snapshot,parse_request(data['request']) if data['mode']=='candidate' else None)
write(root,'snapshot.json',snapshot)
write(root,'validation.json',{**result,'pid':os.getpid(),'input_sha256':data['input_sha256']})
if result['status']!='passed':raise LabError('Independent construction rejection: '+str(result['errors']))
