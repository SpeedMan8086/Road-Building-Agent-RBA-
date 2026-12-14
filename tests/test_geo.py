"""ENG-008 deterministic checks. No Blender result is simulated as qualification."""
from dataclasses import replace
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
from boundary.geometry import BoundaryFit
from boundary.validation import analyze
from geo.contracts import parse_request
from geo.plans import package,dependencies,fuse,GUARD,ALIAS
from geo.qualification import numerical
from geo.sources import REGISTRY,Grid,read
from geo.spatial import register,geographic,TIES
from geo.store import Store
from geo.validation import validate


class ReferenceTests(unittest.TestCase):
    def test_control_and_denial_suite(self):
        report=numerical()
        self.assertEqual(len(report['denied']),9)
        self.assertEqual(len(report['denied']['conflict']['claims']),3)
        self.assertEqual(report['registration']['held_out']['max'],0)
        self.assertEqual(report['registration']['inverse']['max'],0)

    def test_pre_io_denials(self):
        m=REGISTRY['survey']
        with patch('geo.sources.regular_file') as opened:
            for source in (None,replace(m,source='new'),replace(m,revoked=True),replace(m,terms=''),
                           replace(m,sha256='0'*64),replace(m,format='other')):
                with self.assertRaises(LabError):
                    read(source,'c','inspect')
            with self.assertRaises(LabError):
                read(m,'real','derive')
            opened.assert_not_called()

    def test_checksum_before_decode(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake'
            p.write_bytes(b'not JSON')
            with patch('geo.sources.regular_file',return_value=p),self.assertRaisesRegex(LabError,'integrity'):
                read(REGISTRY['levels'],'b','derive')

    def test_registration_denials(self):
        for ties in [TIES[:2],(*TIES[:2],((120,200),(0,20))),
                     (*TIES[:2],((100,190),(-10,0))),(*TIES[:2],((100,190),(11,0)))]:
            with self.assertRaises(LabError):
                register(ties)
        with self.assertRaises(LabError):
            register(checks=[((107,196,3),(4,7,4))])

    def test_axes_and_datum(self):
        t,_=register()
        for axes,unit,z in [('N,E,H','m','LAB-Z'),('E,N,H','ft','LAB-Z'),('E,N,H','m','')]:
            with self.assertRaises(LabError):
                t.map((100,200,0),frame=('LAB-EN',axes,unit,z))
        with self.assertRaises(LabError):
            geographic((0,0,0),frame=('WGS84','lon,lat,h','deg,deg,m','MSL'))

    def test_non_equatorial_roundtrip(self):
        p=(-.003,.007,-4)
        self.assertLess(math.dist(p,geographic(geographic(p),inverse=True)),1e-7)
        for p in [(0,1,0),(0,0,float('nan')),(0,0,True)]:
            with self.assertRaises(LabError):
                geographic(p)

    def test_raster_support(self):
        grid=Grid('b')
        self.assertEqual(grid.sample((95,205))['cells'],[[0,0,.25],[0,1,.25],[1,0,.25],[1,1,.25]])
        self.assertEqual(grid.sample((130,160))['height'],14)
        self.assertIsNone(grid.sample((140,160),'nearest')['height'])
        for p in [(89,160),(150,149),(100,211)]:
            with self.assertRaises(LabError):
                grid.sample(p)

    def test_analytic_adaptive_handoff(self):
        for case in 'bce':
            pkg=package(case)
            v,f,s,ledger=BoundaryFit(pkg.evidence).build()
            metrics,errors=analyze(s,[v[i:i+2] for i in range(0,len(v),2)],pkg.plan())
            self.assertFalse(errors)
            self.assertGreater(metrics['sections'][0]['bank'],0)
            self.assertLess(metrics['sections'][-1]['bank'],0)
            self.assertEqual(len(v),2*(len(f)+1))
            self.assertLess(len(f),257)

    def test_provisional_dependencies(self):
        pkg=package('e')
        v,f,s,ledger=BoundaryFit(pkg.evidence).build()
        i=s.index(15)
        self.assertAlmostEqual(v[2*i+1][2],.30)
        props=dependencies(ledger['stations'],pkg.plan()['hypothesis'])[i]['properties']
        self.assertEqual(props['bank']['status'],'provisional')
        self.assertEqual(props['width']['status'],'derived')
        self.assertIn('e-right-1:Z',props['bank']['bracketing_components'])
        self.assertIn('e-right-3:Z',props['bank']['bracketing_components'])
        with self.assertRaises(LabError):
            fuse('e',**pkg.provenance['raw'])

    def test_order_independent_height_join(self):
        pkg=package('c')
        raw=pkg.provenance['raw']
        self.assertEqual(pkg.evidence,fuse('c',raw['survey'],raw['levels'][::-1]).evidence)

    def test_recovery_comparison(self):
        self.assertEqual(validate({'protected':1},{'protected':2})['status'],'failed')
        self.assertEqual(validate({'protected':1},{'protected':1})['status'],'passed')

    def test_code_pins(self):
        pins=json.loads((ROOT/'geo/script_pins.json').read_text())
        import hashlib
        for path,digest in pins.items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest)


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.store=Store.create(Path(d.name).resolve()/'authority')
        self.store.register('geo001',dict(sha256='a'*64,revision='b'*64))
        self.req=parse_request(self.store.issue('hairpin','SYNTHETIC_ENGINEER_ENG008'))

    def test_physics_alias_and_uncertain_denied(self):
        for target in (GUARD,ALIAS,'Unknown','1ROAD','Protected_Sentinel'):
            for field in ('create_objects','edit_objects'):
                with self.assertRaises(LabError):
                    replace(self.req,scope={**self.req.scope,field:[target]}).checked()
        with self.assertRaises(LabError):
            replace(self.req,operation='duplicate_for_physics').checked()

    def test_exact_plan(self):
        for field in ('transform_revision','manifests','provenance_sha256','evidence','material','target','hypothesis'):
            with self.assertRaises(LabError):
                replace(self.req,parameters={**self.req.parameters,field:'tampered'}).checked()

    def test_replay(self):
        self.store.claim(self.req)
        with self.assertRaises(LabError):
            self.store.claim(self.req)

    def test_stale_revoked(self):
        with self.assertRaises(LabError):
            self.store.claim(replace(self.req,geometry_revision='c'*64))
        self.store.revoke(self.req.approval_id)
        with self.assertRaises(LabError):
            self.store.claim(self.req)

    def test_expired(self):
        with patch('geo.store.time.time',return_value=1e12),self.assertRaises(LabError):
            self.store.claim(self.req)
