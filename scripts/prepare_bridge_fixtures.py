"""Create only the two known synthetic fixtures and a private trusted host config."""

from dataclasses import asdict
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.contracts import Limits, bounded_hash, reject_links
from bridge.host import command, verify_scripts
from bridge.process import bounded_process
from lab.contracts import LabError, read_json, write_json
from lab.runner import check_executable, controlled_environment, run_lab
from rba.doctrine import load_doctrine


def prepare(parent, binary):
    load_doctrine(ROOT)
    verify_scripts()
    parent = reject_links(parent)
    if not parent.is_dir():
        raise LabError("Parent must exist")
    binary = check_executable(binary,read_json(ROOT/"lab/manifest.json"))
    root = Path(tempfile.mkdtemp(prefix="eng003-",dir=parent))
    inputs, runs, creator = (root/name for name in ("inputs","runs","scene-creation"))
    for directory in (inputs,runs,creator):
        directory.mkdir()
    road = run_lab(binary,root)
    process = bounded_process(command(binary,"create",creator),cwd=creator,env=controlled_environment(creator),
                              timeout=60,output_limit=1024*1024)
    write_json(creator/"creation_process.json",process)
    if process["returncode"]!=0 or process["failure"]:
        raise LabError("Synthetic scene creation failed")
    config = {"schema_version":1,"fixture_root":str(inputs),"workspace_root":str(runs),
              "blender":str(binary),"limits":asdict(Limits()),"fixtures":{}}
    for name,source in (("road001",Path(road["workspace"])/"road001.blend"),
                        ("rtp_scene001",creator/"rtp_scene001.blend")):
        bounded_hash(source,Limits().input_bytes)
        destination = inputs/(name+".blend")
        with source.open("rb") as src,destination.open("xb") as dst:
            shutil.copyfileobj(src,dst)
        config["fixtures"][name] = {"filename":destination.name,"sha256":bounded_hash(destination,Limits().input_bytes)}
    write_json(root/"host_config.json",config)
    load_doctrine(ROOT)
    return root/"host_config.json"


if __name__ == "__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-parent",type=Path,required=True)
    parser.add_argument("--blender",type=Path,required=True)
    args=parser.parse_args()
    print(prepare(args.output_parent,args.blender))
