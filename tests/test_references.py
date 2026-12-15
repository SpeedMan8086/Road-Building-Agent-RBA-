"""Offline ENG-009 qualification. Actual Blender requires check_references.py."""
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.contracts import LabError
from geo.plans import Conflict,GUARD,ALIAS,fuse
from geo.spatial import TIES,register
from boundary.geometry import BoundaryFit
from references.intake import LAB,Intake,verify_admission
from mutation.contracts import revision
from references.adapters import Mosaic,points,parse_tile
from references.plans import plan,dependencies
from references.qualification import numerical
from references.spatial import Tangent,SITE
from references.contracts import parse_request
from references.store import Store
from references.validation import validate


def local(root,grant=LAB.processing):
    return Intake(root,list(LAB.sources.values()),LAB.acquisition,grant)


class IntakeTests(unittest.TestCase):
    def test_clock_before_open(self):
        grant=replace(LAB.processing,expires=1)
        with patch('references.intake.time') as clock, patch('references.intake.regular_file',side_effect=AssertionError) as opened:
            clock.time.return_value=math.nan
            with self.subTest(expired=True), self.assertRaises(LabError):
                LAB.authorize('survey.csv','b','derive',grant)
            for value in (math.nan,math.inf,-math.inf,-1,True,None,'0',2**53):
                clock.time.return_value=value
                with self.subTest(value=value), self.assertRaises(LabError):
                    LAB.batch('b')
            for error in (OSError,OverflowError,ValueError):
                clock.time.side_effect=error
                with self.subTest(error=error), self.assertRaises(LabError):
                    LAB.batch('b')
            opened.assert_not_called()

    def test_receipt_time_at_both_boundaries(self):
        receipt=LAB.receive('survey.csv','b')
        data,fresh=LAB.batch('b')
        now='2025-01-01T00:00:00+00:00'
        future='2090-01-01T00:00:00+00:00'
        with patch('references.intake.time') as clock, patch.object(LAB,'batch',return_value=(data,fresh)):
            clock.time.return_value=1735689600
            record=dict(fresh,utc=dict.fromkeys(LAB.sources,now))
            self.assertEqual(verify_admission('b',record,revision(record)),revision(fresh['scope']))
            self.assertEqual(LAB.admit(replace(receipt,received_utc=now),'b','derive'),receipt.payload)
            for stamp in (future,'2025-02-30T00:00:00+00:00',now.replace('T',' '),None):
                record['utc']['survey.csv']=stamp
                with self.subTest(admit=stamp), self.assertRaises(LabError):
                    LAB.admit(replace(receipt,received_utc=stamp),'b','derive')
                with self.subTest(verify=stamp), self.assertRaises(LabError):
                    verify_admission('b',record,revision(record))
            record['utc']['survey.csv']=future
            for value in (math.nan,math.inf):
                clock.time.return_value=value
                with self.subTest(late=value), self.assertRaises(LabError):
                    verify_admission('b',record,revision(record))
            clock.time.return_value=LAB.processing.expires
            with self.assertRaises(LabError):
                LAB.authorize('survey.csv','b','derive',LAB.processing)

    def test_preopen(self):
        with patch('references.intake.regular_file') as opened:
            for name in ('foo.csv','survey.csv:stream','../levels.csv','/levels.csv','https://sample'):
                with self.assertRaises(LabError):
                    LAB.receive(name,'b')
            for change in [dict(terms=''),dict(revoked=True),dict(expires=1),dict(expires=math.nan),
                           dict(cases=('c',)),dict(bounds=(0,1,2,3)),dict(max_total=10)]:
                with self.assertRaises(LabError):
                    local(LAB.root,replace(LAB.processing,**change)).batch('b')
            opened.assert_not_called()

    def test_receipt_not_processing_right(self):
        lab=local(LAB.root,replace(LAB.processing,revoked=True))
        receipt=lab.receive('survey.csv','c')
        with self.assertRaises(LabError):
            lab.admit(receipt,'c','derive')

    def test_substitution_and_scope(self):
        r=LAB.receive('survey.csv','b')
        for receipt,case,op in [(r,'c','derive'),(r,'b','redistribute'),(r,'b','sample'),
                                (replace(r,payload=b'bad'),'b','derive'),(replace(r,digest='0'*64),'b','derive')]:
            with self.assertRaises(LabError):
                LAB.admit(receipt,case,op)

    def test_quarantine_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            for raw in (b'PK\x03\x04',b'\x1f\x8b',b'x'*16385):
                (root/'levels.csv').write_bytes(raw)
                with self.assertRaises(LabError):
                    local(root).receive('levels.csv','b')
            (root/'levels.csv').write_bytes(b'other')
            receipt=local(root).receive('levels.csv','b')
            with self.assertRaises(LabError):
                LAB.admit(receipt,'b','derive')

    def test_integrity_pins(self):
        for path,h in json.loads((ROOT/'references/script_pins.json').read_text()).items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),h)


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.data,_=LAB.batch('b')

    def test_oracle(self):
        result=numerical()
        self.assertEqual(len(result['samples']),10)
        self.assertLess(result['errors_m']['held_out']['max'],1e-7)

    def test_origins_and_vertical(self):
        t=Tangent((134.,36.,123.))
        p=(134.001,35.999,134.)
        self.assertLess(math.dist(p,t.inverse(t.forward(p))),1e-7)
        for frame in [('JGD2011','lon,lat,h','deg,deg,m','ellipsoid'),
                      ('WGS84','lat,lon,h','deg,deg,m','ellipsoid'),
                      ('WGS84','lon,lat,h','deg,deg,m','orthometric')]:
            with self.assertRaises(LabError):
                Tangent(SITE.origin,frame)
        with self.assertRaises(LabError):
            SITE.forward((140,36,0))

    def test_registration_guard(self):
        for q in [(-10,0),(11,0),(0,9)]:
            with self.assertRaises(LabError):
                register((*TIES[:2],((100,190),q)))

    def test_malformed_xml(self):
        raw=self.data['west.xml']
        for bad in (b'<!DOCTYPE x>'+raw,b'<?xml?>'+raw,raw+b'&abc;',raw+b'<x/>',
                    raw.replace(b'<row>',b'<row href="http://example">'),
                    raw.replace(b'rows="7"',b'rows="99"'),raw.replace(b'LAB-Z',b'EGM96'),
                    raw.replace(b'east south',b'south east'),raw.replace(b'10 10',b'0 10'),
                    raw.replace(b'-4',b'NaN'),raw.replace(b'unit=',b'unknown=')):
            with self.assertRaises(LabError):
                parse_tile(bad,'west')

    def test_seam_and_mask(self):
        grid=Mosaic(self.data)
        self.assertEqual(grid.sample([120,200])['source'],'west.xml')
        self.assertEqual(grid.sample([125,195])['cells'],[[1,0,.25],[1,1,.25],[2,0,.25],[2,1,.25]])
        self.assertEqual(grid.sample([140,160])['blocked'],'nodata')
        self.assertIsNone(grid.sample([130,175])['height'])
        self.assertEqual(grid.sample([150,150])['height'],18)
        for p in ((89,150),(150,211)):
            with self.assertRaises(LabError):
                grid.sample(p)
        self.data['east.xml']=self.data['east.xml'].replace(b'<row>-1 ',b'<row>-2 ')
        with self.assertRaises(Conflict):
            Mosaic(self.data)

    def test_bad_controls(self):
        raw=self.data['survey.csv']
        for old,new in [(b'asphalt_edge',b'paint'),(b'survey-b',b'survey-c'),(b'lon,lat',b'lat,lon'),
                        (b'140.0',b'inf'),(b'b-left-1,',b'b-left-0,'),(b'feature',b'feature,extra')]:
            with self.assertRaises(LabError):
                points(raw.replace(old,new),'b','survey')

    def test_unresolved(self):
        xy=points(self.data['survey.csv'],'b','survey')
        z=points(self.data['levels.csv'],'b','levels')
        with self.assertRaises(Conflict) as result:
            fuse('b',xy,[*z,dict(z[0],height=-20)])
        self.assertEqual(len(result.exception.record['claims']),3)
        for x,y in [(xy[1:],z),(xy,z[1:])]:
            with self.assertRaises(LabError):
                fuse('b',x,y)

    def test_cubic_support(self):
        p=plan('hairpin')
        v,f,s,ledger=BoundaryFit(p['evidence']).build()
        self.assertEqual(len(f),72)
        rows=dependencies(ledger['stations'],p)
        self.assertTrue(any(len(r['properties']['width']['support'])==8 for r in rows))

    def test_missing_component_support(self):
        p=plan('provisional')
        v,f,s,ledger=BoundaryFit(p['evidence']).build()
        i=s.index(15)
        self.assertAlmostEqual(v[2*i+1][2],.30)
        row=dependencies(ledger['stations'],p)[i]['properties']
        self.assertEqual(row['bank']['status'],'provisional')
        self.assertEqual(row['width']['status'],'derived')
        self.assertEqual([k for k in row['bank']['support'] if k.startswith('e-right') and k.endswith(':Z')],
                         ['e-right-1:Z','e-right-3:Z'])

    def test_protected_authority(self):
        with tempfile.TemporaryDirectory() as d:
            store=Store.create(Path(d).resolve()/'authority')
            store.register('geo001',dict(sha256='a'*64,revision='b'*64))
            req=parse_request(store.issue('irregular','SYNTHETIC_ENGINEER_ENG009'))
            for name in (GUARD,ALIAS,'ambiguous'):
                for field in ('edit_objects','create_objects'):
                    with self.assertRaises(LabError):
                        replace(req,scope={**req.scope,field:[name]}).checked()
            for op in ('export_collision','rename','modify_shared_material','duplicate_physics'):
                with self.assertRaises(LabError):
                    replace(req,operation=op).checked()
            for key in ('rights','transform_revision','manifests','provenance_sha256'):
                with self.assertRaises(LabError):
                    replace(req,parameters={**req.parameters,key:None}).checked()
            store.claim(req)
            with self.assertRaises(LabError):
                store.claim(req)

    def test_recovery(self):
        self.assertEqual(validate({'alias':1},{'alias':2})['status'],'failed')

class AdditionalProtectionTests(unittest.TestCase):
    def test_revoked_acquisition(self):
        lab=Intake(LAB.root,list(LAB.sources.values()),replace(LAB.acquisition,revoked=True),LAB.processing)
        with patch('references.intake.regular_file') as opened,self.assertRaises(LabError):
            lab.batch('b')
        opened.assert_not_called()

    def test_link_rejection_without_read(self):
        # Simulate Windows junction classification independent of symlink permissions.
        with patch.object(Path,'is_junction',return_value=True),patch.object(Path,'open') as opened:
            with self.assertRaises(LabError):
                LAB.receive('survey.csv','b')
            opened.assert_not_called()

    def test_unapproved_format(self):
        sources=list(LAB.sources.values())
        for change in [dict(frame='JGD2011'),dict(vertical='MSL'),dict(units='ft'),dict(kind='GeoJSON')]:
            bad=replace(sources[0],**change)
            lab=Intake(LAB.root,[bad],LAB.acquisition,LAB.processing)
            with patch('references.intake.regular_file') as opened,self.assertRaises(LabError):
                lab.batch('b')
            opened.assert_not_called()

    def test_visual_contract(self):
        p=plan('irregular')
        self.assertEqual((p['material'],p['uv'],p['meters_per_repeat']),('RoadWhiteLines','RoadUV',4))
        v,f,s,ledger=BoundaryFit(p['evidence']).build()
        self.assertEqual((len(v),len(f)),(52,25))
        self.assertGreater(v[0][2],v[1][2])
        self.assertLess(v[-2][2],v[-1][2])
        self.assertTrue({10,12,14,28,30,32}.issubset(s))

    def test_stale_and_revoked_request(self):
        with tempfile.TemporaryDirectory() as d:
            store=Store.create(Path(d).resolve()/'authority')
            store.register('geo001',dict(sha256='a'*64,revision='b'*64))
            req=parse_request(store.issue('provisional','SYNTHETIC_ENGINEER_ENG009'))
            with self.assertRaises(LabError):
                store.claim(replace(req,geometry_revision='c'*64))
            store.revoke(req.approval_id)
            with self.assertRaises(LabError):
                store.claim(req)
