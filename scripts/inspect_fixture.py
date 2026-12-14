"""Engineering CLI: fixture IDs only. No arbitrary file/script/save requests."""

import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.contracts import LabError, parse_request
from bridge.host import inspect_fixture


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-config",type=Path,required=True,help="Trusted engineer configuration, never a model request")
    parser.add_argument("--fixture",required=True)
    parser.add_argument("--mode",default="stored")
    args=parser.parse_args()
    try:
        request=parse_request({"fixture_id":args.fixture,"mode":args.mode})
        workspace,result=inspect_fixture(args.host_config,request)
    except (LabError,ValueError,OSError) as exc:
        print(f"INSPECTION DENIED/FAILED: {exc}",file=sys.stderr)
        return 1
    print(f"COMPLETE stored synthetic inspection: {workspace}")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
