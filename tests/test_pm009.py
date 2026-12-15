"""Independent PM supplement. Never update engineering pins at runtime."""
from dataclasses import replace
from pathlib import Path
import hashlib
import json
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.contracts import LabError
from mutation.contracts import revision
from mutation.storage import write
from references.adapters import Mosaic
from references.contracts import parse_request
from references.intake import LAB, Intake
from references.plans import plan
from references.store import Store


class PMTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name).resolve()

    def test_reviewed_files(self):
        pins=json.loads((ROOT/'references/script_pins.json').read_text())
        changes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in pins}
        changed={p:h for p,h in changes.items() if pins[p]!=h}
        for p,h in changed.items():
            print('PIN_DIFF',p,h,flush=True)
        self.assertFalse(changed)

    def test_saved_samples(self):
        cases=[
            ((100,200),'nearest','west',-1,'observed',[[1,1,1]]),
            ((95,205),'nearest','west',-1,'derived',[[1,1,1]]),
            ((96,204),'nearest','west',-1,'derived',[[1,1,1]]),
            ((95,205),'bilinear','west',-2.5,'derived',[[0,0,.25],[0,1,.25],[1,0,.25],[1,1,.25]]),
            ((120,200),'nearest','west',1,'observed',[[1,3,1]]),
            ((130,200),'bilinear','east',2,'observed',[[1,1,1]]),
            ((150,150),'nearest','east',18,'observed',[[6,3,1]]),
            ((140,160),'nearest','east',None,'unresolved',[[5,2,1]]),
            ((110,175),'bilinear','west',None,'unresolved',[[3,2,.5],[4,2,.5]])]
        grid=Mosaic(LAB.batch('b')[0])
        path=self.root/'samples.json'
        write(path,[grid.sample(p,m) for p,m,*_ in cases])
        for sample,(p,m,t,h,status,cells) in zip(json.loads(path.read_text()),cases,strict=True):
            self.assertEqual((sample['en'],sample['method'],sample['source'],sample['height'],sample['status'],sample['cells']),
                             (list(p),m,t+'.xml',h,status,cells))
            self.assertEqual(sample['centers'],[[(90 if t=='west' else 120)+10*j,210-10*i] for i,j,w in cells])
            self.assertEqual(sample['source_sha256'],LAB.sources[t+'.xml'].checksum)
            self.assertEqual(sample['blocked'],{(140,160):'nodata',(110,175):'grade break'}.get(p))
        for row in json.loads(path.read_text()):
            print('PM_SAMPLE',json.dumps(row,sort_keys=True),flush=True)
        with self.assertRaises(LabError):
            grid.sample((151,150))

    def test_persisted_admissions(self):
        store=Store.create(self.root/'authority')
        store.register('geo001',dict(sha256='a'*64,revision='b'*64))
        for name,case in [('irregular','b'),('hairpin','c'),('provisional','e')]:
            req=store.issue(name,'SYNTHETIC_ENGINEER_ENG009')
            path=self.root/(case+'.json')
            write(path,req)
            saved=json.loads(path.read_text())
            parse_request(saved)
            self.assertEqual(saved['parameters']['admission_sha256'],plan(name)['admission_sha256'])
            audit=saved['admission']
            self.assertEqual(revision(audit),saved['receipt_sha256'])
            print('PM_RECEIPT',case,saved['parameters']['admission_sha256'],saved['receipt_sha256'],
                  json.dumps(audit['utc'],sort_keys=True),flush=True)
            self.assertEqual(audit['case'],case)
            self.assertEqual(revision(audit['scope']),saved['parameters']['admission_sha256'])
            self.assertEqual(audit['scope']['processing'],revision(vars(LAB.processing)))
            self.assertEqual(audit['scope']['acquisition'],revision(vars(LAB.acquisition)))
            self.assertEqual(set(audit['scope']['sources']),set(LAB.sources))
            for key,row in audit['scope']['sources'].items():
                self.assertEqual(row['digest'],LAB.sources[key].checksum)
                self.assertEqual(row['size'],(LAB.root/key).stat().st_size)
                self.assertEqual(row['operation'],'sample' if key.endswith('.xml') else 'derive')
                self.assertTrue(audit['utc'][key].endswith('+00:00'))
            for field in ('admission','receipt_sha256'):
                with self.assertRaises(LabError):
                    parse_request({k:v for k,v in saved.items() if k!=field})
            for change in ('case','operation','digest','processing','utc'):
                bad=json.loads(path.read_text())
                a=bad['admission']
                if change=='case':
                    a['case']='other'
                elif change=='utc':
                    a['utc']={}
                elif change=='processing':
                    a['scope'][change]='0'*64
                else:
                    a['scope']['sources']['survey.csv'][change]='bad'
                bad['receipt_sha256']=revision(a)
                with self.assertRaises(LabError):
                    parse_request(bad)
        store.claim(parse_request(saved))
        with self.assertRaises(LabError):
            store.claim(parse_request(saved))

    def test_recheck_grants_and_bytes(self):
        receipt=LAB.receive('levels.csv','e')
        for changes in (dict(revoked=True),dict(expires=0)):
            lab=Intake(LAB.root,list(LAB.sources.values()),LAB.acquisition,replace(LAB.processing,**changes))
            with self.assertRaises(LabError):
                lab.admit(receipt,'e','derive')
        with self.assertRaises(LabError):
            LAB.admit(replace(receipt,payload=b'changed'),'e','derive')
