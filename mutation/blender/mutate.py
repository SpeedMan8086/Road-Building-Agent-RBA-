from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from mutation.blender.common import job,change,save
root,data=job()
change(root,data)
save(root)
