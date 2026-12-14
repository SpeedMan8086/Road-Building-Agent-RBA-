"""Trusted engineering CLI. Operator issuance is separate from request execution."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from mutation.host import prepare,execute,recover
from mutation.store import Store
from mutation.contracts import parse_request
from mutation.storage import write
from bridge.contracts import bounded_json


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    a=sub.add_parser('prepare');a.add_argument('--output-parent',type=Path,required=True)
    a=sub.add_parser('issue');a.add_argument('--lab',type=Path,required=True);a.add_argument('--fixture',choices=['road001','guard001'],required=True)
    a.add_argument('--synthetic-operator',required=True);a.add_argument('--request-output',type=Path,required=True)
    a=sub.add_parser('execute');a.add_argument('--lab',type=Path,required=True);a.add_argument('--request',type=Path,required=True)
    a=sub.add_parser('recover');a.add_argument('--lab',type=Path,required=True)
    a=sub.add_parser('revoke');a.add_argument('--lab',type=Path,required=True);a.add_argument('--approval-id',required=True)
    args=p.parse_args()
    if args.action=='prepare': print(prepare(args.output_parent));return
    if args.action=='issue':
        req=Store(args.lab/'authority').issue(args.fixture,args.synthetic_operator)
        write(args.request_output,req);print('Issued synthetic approval '+req['approval_id']);return
    if args.action=='execute':r=execute(args.lab,parse_request(bounded_json(args.request,65536)))
    elif args.action=='recover':r=recover(args.lab)
    else:Store(args.lab/'authority').revoke(args.approval_id);r={'status':'revoked'}
    print(json.dumps(r,indent=2))


if __name__=='__main__':main()
