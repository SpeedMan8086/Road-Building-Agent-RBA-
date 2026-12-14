"""ENG-006 independent numerical/authority tests; Blender runs are separate."""
import copy,json,math,tempfile,unittest,os,subprocess
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from dataclasses import replace
from unittest.mock import patch
from bridge.contracts import LabError
from boundary.geometry import BoundaryFit,SurveyFrame,Observation,asymmetric,constrain,cross_section,elevation_constraint,connect,curve_value
from boundary.plans import catalogue,scope
from boundary.contracts import BoundaryRequest,parse_request
from boundary.store import Store
from boundary.validation import analyze,stats,nearest,validate,check_ledger
from boundary.fixtures.oracle import reference,frame,length


def evidence(name='irregular_s'):return copy.deepcopy(catalogue()[name]['evidence'])


class BoundaryGeometryTests(unittest.TestCase):
    def test_independent_counts_and_frames(self):
        for name in ('asymmetric_z','hairpin','continuation'):
            e=evidence(name);fit=BoundaryFit(e)
            self.assertNotEqual(sum(o.side=='left' for o in fit.observations),sum(o.side=='right' for o in fit.observations))
            v,f,s,l=fit.build();self.assertTrue(all(o.station in s for o in fit.observations))
            self.assertEqual(len(v),2*len(s));self.assertEqual(len(f),len(s)-1)
            for x in (0,fit.frame.length*.31,fit.frame.length):
                m=cross_section(*fit.pair(x),fit.frame,x);self.assertLess(abs(m['skew']),1e-10);self.assertGreater(m['edge_length_3d'],0)

    def test_oracle_errors_and_anchors_all_shapes(self):
        for name,p in catalogue().items():
            fit=BoundaryFit(p['evidence']);v,f,s,l=fit.build(p['edit']);m,errors=analyze(s,[v[i:i+2] for i in range(0,len(v),2)],p)
            self.assertEqual(errors,[],name)
            self.assertLess(max(x['held_out_reference_3d_m']['max'] for x in m['sides'].values()),.01)

    def test_anchored_asymmetric_modes(self):
        fit=BoundaryFit(evidence('asymmetric_z'));l,r=fit.pair(0);w=math.dist(l[:2],r[:2])
        a,b=asymmetric(l,r,w+.4,fit.frame,0,'lock_z');self.assertEqual(a,l);self.assertEqual(b[2],r[2])
        a,b=asymmetric(l,r,w+.4,fit.frame,0,'keep_bank');self.assertEqual(a,l)
        self.assertAlmostEqual(math.atan2(l[2]-r[2],w),math.atan2(a[2]-b[2],w+.4))
        with self.assertRaises(LabError):asymmetric(l,r,w+.4,fit.frame,0,'keep_bank',('z',))

    def test_irregularities_and_camber_sign(self):
        fit=BoundaryFit(evidence());L=fit.frame.length
        for s in (10,12,14,28,30,32):
            for side,p in zip(('left','right'),fit.pair(s)):self.assertLess(math.dist(p,reference('b',s,side)),1e-12)
        self.assertGreater(cross_section(*fit.pair(0),fit.frame,0)['bank'],0)
        self.assertEqual(cross_section(*fit.pair(20),fit.frame,20)['bank'],0)
        self.assertLess(cross_section(*fit.pair(L),fit.frame,L)['bank'],0)

    def test_shape_preserving_cubic_and_sharp(self):
        for s in [i*.1 for i in range(91)]:
            value=curve_value([0,2,5,9],[0,1,1.1,3],s,'cubic')
            self.assertTrue(0<=value<=3)
        self.assertAlmostEqual(curve_value([0,2,5],[0,3,0],3,'cubic',[2]),2)
        with self.assertRaises(LabError):curve_value([0,2],[0,1],3,'linear')

    def test_axis_constraints_and_protection(self):
        current=[(0,0,0),(2,1,3),(4,0,5)];proposed=[(0,0,0),(2,2,3),(4,0,5)]
        result=constrain(current,proposed,'horizontal',(0,2));self.assertEqual(result[1][2],3)
        with self.assertRaises(LabError):constrain(current,proposed,'vertical')
        with self.assertRaises(LabError):constrain(current,proposed,'horizontal',(1,))
        result=constrain(current,[(0,0,0),(2,1,4),(4,0,5)],'vertical',(0,2));self.assertEqual(result[1][:2],(2.,1.))

    def test_explicit_elevation_constraints_and_conflict(self):
        l,r=(0,3,2),(0,-3,2)
        for bank in (-.1,0,.1):
            a,b=elevation_constraint(l,r,2,bank);self.assertAlmostEqual((a[2]+b[2])/2,2);self.assertAlmostEqual(math.atan2(a[2]-b[2],6),bank)
        with self.assertRaises(LabError):elevation_constraint(l,r,2,.1,(0,))

    def test_ambiguous_correspondence_and_branch_rejected(self):
        e=evidence('hairpin');e['observations'][2]['branch']='neighboring_hairpin'
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence('hairpin');e['observations'][2]['station']=e['observations'][1]['station']
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence('hairpin');e['observations'][2]['xyz'][0]+=.5
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence('hairpin');e['frame']['travel']='unknown'
        with self.assertRaises(LabError):BoundaryFit(e)

    def test_crossings_impossible_offsets_and_zero_width(self):
        fit=BoundaryFit(evidence('hairpin'))
        with self.assertRaises(LabError):cross_section((0,-2,0),(0,2,0),fit.frame,0)
        with self.assertRaises(LabError):cross_section((0,19,0),(0,-2,0),fit.frame,0)
        with self.assertRaises(LabError):cross_section((1,2,0),(0,-2,0),fit.frame,0)

    def test_missing_paint_conflict_and_nonfinite(self):
        for field,value in [('feature','painted_line'),('status','confident'),('xyz',[0,0,float('nan')]),('uncertainty_m',-.1)]:
            e=evidence();e['observations'][0][field]=value
            with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence();e['observations'][1]['id']=e['observations'][0]['id']
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence();e['observations'][0]['xyz'][2]=None
        with self.assertRaises(LabError):BoundaryFit(e)

    def test_provisional_gap_and_no_invented_confidence(self):
        fit=BoundaryFit(evidence('partial'));v,f,s,ledger=fit.build()
        self.assertEqual(ledger['candidate_status'],'provisional');self.assertTrue(ledger['review_required'])
        self.assertTrue(any(row['status']=='provisional' for row in ledger['stations']))
        self.assertTrue(all(row['uncertainty_m'] is None for row in ledger['stations']))
        e=evidence('partial');e['gap']=None
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence('partial');e['gap']['end']=30
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence('partial');e['observations'][-2]['locked'][2]=False
        with self.assertRaises(LabError):BoundaryFit(e)

    def test_translated_seam_and_incompatible_connection(self):
        fit=BoundaryFit(evidence('continuation'));v,f,s,l=fit.build();pair=v[:2];t=fit.frame.at(0)[2]
        old=[(p[0]-4*t[0],p[1]-4*t[1],p[2]) for p in pair]+pair
        joined,faces=connect(old,[(0,1,3,2)],v,f);self.assertEqual(joined[:4],old);self.assertEqual(len(joined),len(v)+2)
        bad=list(v);bad[0]=(v[0][0]+.1,*v[0][1:])
        with self.assertRaises(LabError):connect(old,[(0,1,3,2)],bad,f)

    def test_budgets_and_extrapolation(self):
        fit=BoundaryFit(evidence('hairpin'))
        with self.assertRaises(LabError):fit.build(max_faces=2)
        with self.assertRaises(LabError):fit.pair(-1)
        with self.assertRaises(LabError):fit.build(uniform=.001)

    def test_deviation_statistics_and_independent_corruption(self):
        self.assertEqual(stats([1,2,3])['mean'],2);self.assertAlmostEqual(stats([1,2,3])['rmse'],math.sqrt(14/3))
        self.assertEqual(stats([1,2,3])['p95'],3);self.assertEqual(nearest([1,1,0],[[0,0,0],[2,0,0]]),1)
        p=catalogue()['irregular_s'];v,f,s,l=BoundaryFit(p['evidence']).build();pairs=[list(v[i:i+2]) for i in range(0,len(v),2)]
        pairs[2][0]=(*pairs[2][0][:2],pairs[2][0][2]+.1)
        self.assertIn('boundary_deviation:left',analyze(s,pairs,p)[1])


class BoundaryAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'authority';self.store=Store.create(self.root)
        self.store.register('boundary001',{'sha256':'a'*64,'revision':'b'*64,'snapshot_sha256':'c'*64})
    def req(self):return parse_request(self.store.issue('partial','SYNTHETIC_ENGINEER_ENG006'))

    def test_exact_evidence_scope_uncertainty_binding(self):
        r=self.req();self.assertEqual(parse_request(r.data()),r)
        for field,value in [('tool_version','0.2.0'),('fixture_id','production'),('operation','python'),('schema_version',2)]:
            with self.assertRaises(LabError):replace(r,**{field:value}).checked()
        for key in ('evidence_sha256','uncertainty_policy','edit'):
            p=copy.deepcopy(r.parameters);p[key]='self-authorized'
            with self.assertRaises(LabError):replace(r,parameters=p).checked()
        with self.assertRaises(LabError):parse_request({**r.data(),'script':'anything'})

    def test_expired_stale_replayed_revoked_and_no_acceptance(self):
        r=self.req()
        with self.assertRaises(LabError):self.store.claim(replace(r,geometry_revision='d'*64))
        with patch('boundary.store.time.time',return_value=1e20),self.assertRaises(LabError):self.store.claim(r)
        t=self.store.claim(r)
        with self.assertRaises(LabError):self.store.claim(r)
        with self.assertRaises(LabError):self.store.transition(t,'accepted')
        self.store.revoke(r.approval_id)
        with self.assertRaises(LabError):self.store.active(t)

    def test_ledger_missing_provisional_status_rejected(self):
        r=self.req();fit=BoundaryFit(r.parameters['evidence']);v,f,s,l=fit.build();l.update(evidence_sha256=r.parameters['evidence_sha256'],plan_id=r.plan_id)
        obj={'custom':{'boundary_evidence':json.dumps(l)},'mesh':{'vertices':[{'co':p} for p in [[300.,0.,0.],[301.,0.,0.],[301.,1.,0.],[300.,1.,0.]]],'faces':[{'indices':[0,1,2,3]}]}}
        self.assertEqual(check_ledger(obj,r)[1],s)
        l['candidate_status']='verified';obj['custom']['boundary_evidence']=json.dumps(l)
        with self.assertRaises(LabError):check_ledger(obj,r)

    def test_recovery_semantics_and_nonfinite_rejected(self):
        self.assertEqual(validate({'x':1},{'x':1})['status'],'passed')
        self.assertEqual(validate({'x':1},{'x':2})['status'],'failed')
        with self.assertRaises(LabError):validate({}, {'x':float('inf')})

    def test_gap_conflict_and_malformed_typed_evidence(self):
        e=evidence('partial');o=next(o for o in e['observations'] if o['xyz'][2] is None);o['xyz'][2]=5.;o['status']='verified';o['locked'][2]=True
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence();e['observations'][0]['xyz']=None
        with self.assertRaises(LabError):BoundaryFit(e)
        e=evidence();e['frame']['origin']=None
        with self.assertRaises(LabError):BoundaryFit(e)

    def test_supplied_camber_constraints_and_units_binding(self):
        p=catalogue()['irregular_s'];fit=BoundaryFit(p['evidence'])
        for c in p['section_constraints']:elevation_constraint(*fit.pair(c['station']),c['center_z'],c['bank'],locked=(0,1))
        with self.assertRaises(LabError):elevation_constraint(*fit.pair(0),.5,0,locked=(0,1))
        r=self.req();params=copy.deepcopy(r.parameters);params['evidence_contract']['units']='feet'
        with self.assertRaises(LabError):replace(r,parameters=params).checked()

    def test_right_side_protected_components_deny_width_edit(self):
        e=evidence('asymmetric_bank')
        for o in e['observations']:
            if o['side']=='right':o['locked']=[True,True,True]
        with self.assertRaises(LabError):BoundaryFit(e).build('keep_bank')

    @unittest.skipUnless(sys.platform=='linux','Linux contained worker artifact mode only')
    def test_actual_contained_artifact_private_mode(self):
        target=Path(self.tmp.name)/'artifact'
        code="from mutation.containment import restrict; from pathlib import Path; import sys,os; os.umask(0); restrict(); Path(sys.argv[1]).write_text('synthetic')"
        p=subprocess.run([sys.executable,'-c',code,str(target)],cwd=ROOT,capture_output=True,text=True,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(target.stat().st_mode & 0o777,0o600)

    def test_labelled_preflight_negative_qualification(self):
        from boundary.qualification import negative_cases
        cases=negative_cases();self.assertEqual(len(cases),8)
        self.assertTrue(all(c['state']=='unresolved_blocked' for c in cases.values()))
