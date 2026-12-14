"""Portable contract and independent measurement checks."""
import copy
import math
import sys
import tempfile
import unittest
from pathlib import Path
from dataclasses import replace

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bridge.contracts import LabError
from products.contracts import parse_request
from products.plans import budget,current
from products.store import Store
from products.surface import compare,probe,triangles
from products.validation import uv_check,validate,inventory


def flat():
    return dict(v=[[x,y,0] for x in (0,4,8) for y in (3,-3)],
                edges=[[0,1],[0,2],[1,3],[2,3],[2,4],[3,5],[4,5]],
                f=[[0,1,3,2],[2,3,5,4]],triangles=[[0,1,3],[0,3,2],[2,3,5],[2,5,4]],
                slots=['RoadWhiteLines'],indices=[0,0],
                uv={'RoadUV':[[0,0],[1,0],[1,1],[0,1],[0,1],[1,1],[1,2],[0,2]]})


class ProductTests(unittest.TestCase):
    def test_reference_and_follow_scale(self):
        result=uv_check(flat(),0)
        self.assertEqual(result['max_loop_error'],0)
        self.assertEqual(result['meters_per_uv']['low'],4)
        self.assertEqual(result['meters_per_uv']['high'],6)

    def test_mirrored_or_broken_loop(self):
        for i in (0,4,7):
            m=flat()
            m['uv']['RoadUV'][i][0]+=1
            with self.assertRaises(LabError):uv_check(m,0)

    def test_wrong_material(self):
        m=flat()
        m['indices'][1]=1
        with self.assertRaises(LabError):uv_check(m,0)

    def test_budget(self):
        self.assertEqual(budget(25,3),(1809,3408,1600,3200,100))
        for n,k in [(33,3),(2,4),(0,2),(1,True)]:
            with self.assertRaises(LabError):budget(n,k)

    def test_offset_and_crossing(self):
        m=flat()
        p=copy.deepcopy(m)
        for v in p['v']:v[2]=-.001
        self.assertTrue(compare(m,p,1)[0]['eligible'])
        p['v'][0][2]=.1
        result=compare(m,p,1)[0]
        self.assertFalse(result['eligible'])
        self.assertGreater(result['crossings'],0)

    def test_invalid_normal(self):
        m=flat()
        m['triangles'][0].reverse()
        with self.assertRaises(LabError):list(triangles(m))

    def test_missing_and_ambiguous(self):
        m=flat()
        p=flat()
        for v in p['v']:v[2]=1
        self.assertEqual(probe([(1,0,0),(100,0,0)],list(triangles(m))+list(triangles(p))),([],1,1))

    def test_revision_gate(self):
        d=dict(visual_geometry='a',evidence='derived_complete')
        self.assertTrue(current(d,'a'))
        self.assertFalse(current(d,'b'))
        d['evidence']='provisional'
        self.assertFalse(current(d,'a'))

    def test_recovery_protected_metadata(self):
        self.assertEqual(validate({'shared':1},{'shared':2})['status'],'failed')

    def test_mesh_alias_and_transform(self):
        m=dict(mesh='shared',world=[[int(i==j) for j in range(4)] for i in range(4)])
        snap=dict(scenes=[dict(units=dict(system='METRIC',scale_length=1))],roads={'a':m,'b':copy.deepcopy(m)})
        with self.assertRaises(LabError):inventory(snap,['a','b'])
        snap['roads']['b']['mesh']='separate'
        m['world'][0][3]=1
        with self.assertRaises(LabError):inventory(snap,['a','b'])

    def test_revision_bound_issuance(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Store.create(Path(tmp)/'authority')
            store.register('products001',dict(allowed=['control'],sha256='a'*64,revision='b'*64))
            issuer='SYNTHETIC_ENGINEER_ENG007'
            with self.assertRaises(LabError):store.issue('rebuild',issuer)
            req=parse_request(store.issue('control',issuer))
            with self.assertRaises(LabError):store.claim(replace(req,source_sha256='c'*64))
            with self.assertRaises(LabError):replace(req,parameters={**req.parameters,'offset':.001}).checked()
            store.claim(req)
            with self.assertRaises(LabError):store.claim(req)

    def test_edge_roundoff_does_not_hide_gaps(self):
        counters=[]
        hits,miss,amb=probe([(8.000004,0,0),(8.00002,0,0)],list(triangles(flat())),counters)
        self.assertEqual((len(hits),miss,amb,len(counters)),(1,1,0,1))

    def test_separate_seam_mismatch(self):
        m=flat()
        p=flat()
        for v in p['v']:v[2]-=.001
        p['v'][2][2]+=.025
        result,_=compare(m,p,1)
        self.assertAlmostEqual(result['boundary']['max'],.025)
        self.assertFalse(result['eligible'])
