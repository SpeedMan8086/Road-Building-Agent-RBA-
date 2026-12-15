"""Fixed engineering fault fixture; absent from mutation request/CLI surface."""
from pathlib import Path
import sys
import bpy
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,change,save_guard
root,data=job()
change(root,data)
bpy.data.objects['Protected_Sentinel'].data.vertices[0].co.z+=0.25
save_guard(root,creating=False)
