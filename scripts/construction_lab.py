"""Trusted synthetic construction interface; issuance is not a model tool."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from construction.host import prepare,execute,recover
from construction.store import Store
from construction.plans import catalogue
from construction.contracts import parse_request
from mutation.storage import write
from bridge.contracts import bounded_json


def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
 a=sub.add_parser('prepare');a.add_argument('--output-parent',type=Path,required=True)
 a=sub.add_parser('issue');a.add_argument('--lab',type=Path,required=True);a.add_argument('--plan',choices=catalogue(),required=True);a.add_argument('--synthetic-operator',required=True);a.add_argument('--request-output',type=Path,required=True)
 a=sub.add_parser('execute');a.add_argument('--lab',type=Path,required=True);a.add_argument('--request',type=Path,required=True)
 a=sub.add_parser('recover');a.add_argument('--lab',type=Path,required=True)
 args=p.parse_args()
 if args.action=='prepare':print(prepare(args.output_parent));return
 if args.action=='issue':write(args.request_output,Store(args.lab/'authority').issue(args.plan,args.synthetic_operator));print('Synthetic approval issued');return
 result=execute(args.lab,parse_request(bounded_json(args.request,65536))) if args.action=='execute' else recover(args.lab)
 print(json.dumps(result,indent=2))


if __name__=='__main__':main()
