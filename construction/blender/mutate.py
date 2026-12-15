from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,open_input
from construction.blender.sentinel import save_construction
from bridge.contracts import LabError
from construction.contracts import parse_request
from construction.blender.operations import apply
root,data=job();request=parse_request(data['request'])
if sys.platform=="win32" and request.plan_id!="primitives":
    raise LabError("Unreviewed Windows construction plan")
open_input(root,data);apply(request);save_construction(root,creating=False)
