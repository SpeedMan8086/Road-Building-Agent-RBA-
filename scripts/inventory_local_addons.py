"""Explicitly scoped metadata-only inventory. No imports or execution of addons."""

import argparse
import ast
import json
from pathlib import Path
import sys
import tomllib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.contracts import regular_file, reject_links
from lab.contracts import LabError


def inventory(roots):
    records=[]
    for root in roots:
        root=reject_links(root)
        if not root.is_dir():
            raise LabError("Approved addon root does not exist")
        candidates=sorted(set(root.glob("*.py")) | set(root.glob("*/__init__.py")) | set(root.glob("*/blender_manifest.toml")))
        if len(candidates)>256:
            raise LabError("Too many metadata candidates; narrow the approved root")
        for path in candidates:
            regular_file(path,512*1024)
            record={"local_path":str(path),"module_candidate":path.parent.name if path.name in ("__init__.py","blender_manifest.toml") else path.stem,
                    "status":"metadata only; never imported","metadata":{},"enabled":"unknown"}
            try:
                text=path.read_text(encoding="utf-8-sig" if path.suffix.lower()==".py" else "utf-8")
                if path.suffix.lower()==".toml":
                    info=tomllib.loads(text)
                    keys=("id","name","version","maintainer","license","blender_version_min","blender_version_max","website","wheels")
                else:
                    info={}
                    for node in ast.parse(text).body:
                        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="bl_info" for t in node.targets):
                            info=ast.literal_eval(node.value)
                    keys=("name","version","author","blender","doc_url")
                if type(info) is dict:
                    record["metadata"]={k:info[k] for k in keys if k in info}
            except (ValueError,SyntaxError,UnicodeError,TypeError) as exc:
                record["status"]="metadata unavailable: "+type(exc).__name__
            record["limitations"]="License/redistribution/source/dependencies/headless compatibility require review; presence is not execution permission"
            records.append(record)
    return {"schema_version":1,"private_local_inventory":True,"addons":records}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,action="append",required=True,help="Explicit authorized addon root, not whole AppData")
    parser.add_argument("--output",type=Path,required=True,help="New file in private lab reports; never public Git")
    args=parser.parse_args()
    result=inventory(args.root)
    reject_links(args.output)
    with args.output.open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2)
