"""Actual Blender writes a candidate then waits for bounded host termination."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,change,save
root,data=job()
change(root,data)
save(root)
print('ENG004_CANDIDATE_SAVED_WAITING',flush=True)
time.sleep(120)
