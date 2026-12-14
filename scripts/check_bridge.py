"""Actual Blender qualification of both known fixtures and worker-side denial."""

import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.contracts import FixtureID, InspectionRequest, LabError
from bridge.host import inspect_fixture
from bridge.validation import qualify_expected
from lab.contracts import read_json, write_json


def qualify(config_path):
    road=read_json(ROOT/"lab/fixtures/road001.json")
    scene=read_json(ROOT/"bridge/fixtures/rtp_scene001_expected.json")
    results={}
    for fixture in FixtureID:
        workspace,result=inspect_fixture(config_path,InspectionRequest(fixture))
        qualify_expected(result,road,scene)
        results[fixture.value]={"status":"passed","workspace":str(workspace),"pid":result["pid"]}
    config=read_json(config_path)
    config["limits"]["objects"]=1
    negative_config=config_path.parent/"worker_limit_config.json"
    write_json(negative_config,config)
    try:
        inspect_fixture(negative_config,InspectionRequest(FixtureID.SCENE))
    except LabError as exc:
        if not hasattr(exc,"workspace"):
            raise
        audit=read_json(exc.workspace/"audit.json")
        worker=read_json(exc.workspace/"inspection.json")
        if (audit["processes"][-1]["returncode"]!=17 or worker["status"]!="failed"
                or not any("exceeds bounded" in s for s in worker["errors"])):
            raise LabError("Worker negative case failed for the wrong reason")
        results["actual_worker_denial"]={"status":"passed","workspace":str(exc.workspace),"exit_code":17}
    else:
        raise LabError("Worker limit falsely passed")
    write_json(config_path.parent/"qualification.json",results)
    return results


if __name__=="__main__":
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-config",type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(qualify(args.host_config),indent=2))
