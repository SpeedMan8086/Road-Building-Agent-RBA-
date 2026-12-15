"""Fixed engineering-only protected-object corruption fixture."""
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,open_input,save
from construction.contracts import parse_request
from construction.blender.operations import apply
root,data=job();request=parse_request(data['request']);open_input(root,data);apply(request)
bpy.data.objects['Protected_Sentinel'].data.vertices[0].co.z+=.25
save(root)
