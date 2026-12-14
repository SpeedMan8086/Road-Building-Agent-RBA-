"""Independent geometry/unit/policy tests; Blender evidence is separate."""
import copy,json,math,os,subprocess,sys,tempfile,time
from dataclasses import replace
from pathlib import Path
import unittest
from unittest.mock import patch
from bridge.contracts import LabError
from construction.geometry import (seed,edge_adjust,bank_section,extrude,interpolate,shape_axis,Segment,Sampling,strip,validate_strip)
from construction.contracts import ConstructionRequest,parse_request
from construction.store import Store
from construction.plans import catalogue
from construction.fixtures.oracle import HORIZONTAL_CUBIC_AT_5,VERTICAL_CUBIC_AT_5,arc_length
from mutation.store import exclusive_lock

ROOT=Path(__file__).resolve().parents[1]


class GeometryTests(unittest.TestCase):
    def assertPoints(self,actual,expected):
        self.assertEqual(len(actual),len(expected))
        for a,b in zip(actual,expected):self.assertLess(math.dist(a,b),1e-10)

    def test_seed_exact_and_rotated(self):
        v,f=seed((0,0,0),0,6,4);self.assertPoints(v,[(0,3,0),(0,-3,0),(4,3,0),(4,-3,0)])
        self.assertEqual(f,[(0,1,3,2)])
        v,f=seed((10,20,2),math.pi/2,4,3);self.assertPoints(v,[(8,20,2),(12,20,2),(8,23,2),(12,23,2)])
        v,f=seed((7,-3,1),.3,5.7,8.2);self.assertAlmostEqual(math.dist(v[0],v[1]),5.7);validate_strip(v,f)

    def test_invalid_dimensions_and_nonfinite(self):
        for width in (0,-1,float('nan'),float('inf'),True):
            with self.assertRaises(LabError):seed((0,0,0),0,width,4)
        with self.assertRaises(LabError):seed((0,0,float('nan')),0,6,4)
        with self.assertRaises(LabError):seed((0,0,0),0,6,0)

    def test_anchored_and_midpoint_3d_length(self):
        l,r=edge_adjust((3,4,0),(0,0,0),10,metric='3d',anchor='right',mode='keep_bank')
        self.assertPoints([l,r],[(6,8,0),(0,0,0)])
        l,r=edge_adjust((3,4,0),(0,0,0),10,metric='3d',anchor='midpoint',mode='keep_bank')
        self.assertPoints([l,r],[(4.5,6,0),(-1.5,-2,0)])
        l,r=edge_adjust((3,4,12),(0,0,0),26,metric='3d',anchor='right',mode='keep_bank')
        self.assertAlmostEqual(math.dist(l,r),26)

    def test_width_modes_and_constraints(self):
        l,r=(0,3,.3),(0,-3,-.3)
        self.assertPoints(edge_adjust(l,r,8),[(0,4,.3),(0,-4,-.3)])
        self.assertPoints(edge_adjust(l,r,8,mode='keep_bank'),[(0,4,.4),(0,-4,-.4)])
        self.assertPoints(edge_adjust(l,r,8,anchor='left'),[(0,3,.3),(0,-5,-.3)])
        with self.assertRaises(LabError):edge_adjust(l,r,8,mode='keep_bank',locked=('z',))
        with self.assertRaises(LabError):edge_adjust(l,r,8,locked=('y',))
        with self.assertRaises(LabError):edge_adjust((0,0,1),(0,0,0),2)
        with self.assertRaises(LabError):edge_adjust(l,r,8,metric='3d',mode='lock_z')

    def test_terminal_extrusion_shared_seam(self):
        v,f=seed((0,0,0),0,6,4);out,faces=extrude(v,f,(2,3),(5,0,.5),6,0)
        self.assertEqual(out[:4],v);self.assertEqual(faces[:1],f)
        self.assertPoints(out[-2:],[(9,3,.5),(9,-3,.5)]);self.assertEqual(faces[-1],(2,3,5,4))
        out,faces=extrude(out,faces,(4,5),(4,2,.5),6,math.atan2(2,4));validate_strip(out,faces)
        for edge in ((0,1),(3,2),(0,3)):
            with self.assertRaises(LabError):extrude(v,f,edge,(5,0,0),6,0)
        with self.assertRaises(LabError):extrude(v,f,(2,3),(0,0,1),6,0)
        with self.assertRaises(LabError):extrude(v,f,(2,3),(5,0,0),6,0,reference='guess')
        with self.assertRaises(LabError):extrude(v,f,(2,3),(-5,0,0),6,0)

    def test_interpolation_independent_linear_cubic(self):
        x=[0,2,5,9];anchors=[0,1,3]
        self.assertAlmostEqual(interpolate(x,[0,3,0,0],anchors)[2],12/7)
        self.assertAlmostEqual(interpolate(x,[0,3,0,0],anchors,method='cubic')[2],HORIZONTAL_CUBIC_AT_5)
        self.assertAlmostEqual(interpolate(x,[0,1,.7,2],anchors,method='cubic')[2],VERTICAL_CUBIC_AT_5)
        self.assertAlmostEqual(interpolate(x,[0,1,.7,2],anchors,method='cubic',sharp=[1])[2],10/7)

    def test_interpolation_axis_locks_and_anchors(self):
        v=[(0,0,0),(2,3,.2),(5,0,.7),(9,0,1)]
        out=shape_axis(v,[0,2,5,9],[0,1,3],'horizontal')
        self.assertEqual([p[2] for p in out],[p[2] for p in v])
        for i in (0,1,3):self.assertEqual(out[i],v[i])
        out=shape_axis(v,[0,2,5,9],[0,1,3],'vertical');self.assertEqual([p[:2] for p in out],[p[:2] for p in v])

    def test_cubic_overshoot_and_invalid_inputs(self):
        x=[i/10 for i in range(21)];y=[0.]*21;y[10]=1;y[20]=1.001
        z=interpolate(x,y,[0,10,20],method='cubic');self.assertTrue(all(0<=v<=1.001 for v in z))
        for x,a in [([0,0,2],[0,2]),([0,2,1],[0,2]),([0,1,2],[1,2]),([0,1,2],[0,0,2])]:
            with self.assertRaises(LabError):interpolate(x,[0,1,2],a)
        with self.assertRaises(LabError):interpolate([0,1],[0,float('inf')],[0,1])
        with self.assertRaises(LabError):interpolate([0,1],[0,1],[0,1],sharp=[4])

    def test_banking_sign_width_center_locks(self):
        for angle in (-math.atan(.1),0,math.atan(.1)):
            a,b=bank_section((0,3,2),(0,-3,2),angle)
            self.assertEqual(a[:2],(0,3));self.assertEqual(b[:2],(0,-3));self.assertAlmostEqual((a[2]+b[2])/2,2)
            self.assertAlmostEqual(math.atan2(a[2]-b[2],6),angle)
        with self.assertRaises(LabError):bank_section((0,3,2),(0,-3,2),.1,locked=['z'])
        with self.assertRaises(LabError):bank_section((0,3,2),(0,-3,2),math.pi/2)

    def test_adaptive_shapes_and_anchors(self):
        for name in ('s_bend','hairpin','touge001'):
            p=catalogue()[name];segments=[Segment(**s) for s in p['segments']]
            v,f,stations=strip(segments,Sampling(**p['sampling']))
            self.assertEqual(len(v),2*len(stations));self.assertLessEqual(len(f),256)
            expected=sum(arc_length(s.kind,s.length,s.radius,s.angle,s.offset) for s in segments)
            self.assertAlmostEqual(stations[-1]['chainage'],expected,places=6)
            for i,s in enumerate(segments):
                for u in s.anchors:
                    self.assertTrue(any(t['segment']==i and t['u']==u for t in stations) or (i>0 and u==0))
            uniform=strip(segments,Sampling(**p['sampling']),uniform=1.)
            self.assertLess(len(f),len(uniform[1]))

    def test_tight_radius_budget_and_self_intersection(self):
        with self.assertRaises(LabError):strip([Segment('arc',radius=2,angle=math.pi)])
        with self.assertRaises(LabError):strip([Segment('arc',radius=25,angle=math.pi)],Sampling(max_faces=2))
        with self.assertRaises(LabError):strip([Segment('arc',radius=25,angle=math.pi)],Sampling(chord=1e-20,max_depth=1))
        with self.assertRaises(LabError):strip([Segment('line',length=10),Segment('line',length=10,width=(7,7))])
        v,f=seed((0,0,0),0,6,4);v[2],v[3]=v[3],v[2]
        with self.assertRaises(LabError):validate_strip(v,f)
        v,f=seed((0,0,0),0,6,4);v[3]=v[0]
        with self.assertRaises(LabError):validate_strip(v,f)
        with self.assertRaises(LabError):strip([Segment('arc',radius=25,angle=math.pi)]*3)


class ConstructionPolicyTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.store=Store.create(self.root/'authority');self.store.register('construction001',{'sha256':'a'*64,'revision':'b'*64})

    def request(self):return parse_request(self.store.issue('touge001','SYNTHETIC_ENGINEER_ENG005'))

    def test_request_binds_exact_creation_scope_and_parameters(self):
        r=self.request();self.assertEqual(parse_request(r.data()),r)
        for field,value in [('fixture_id','production'),('operation','python'),('tool_version','next'),('schema_version',1),('plan_id','unknown')]:
            with self.assertRaises(LabError):replace(r,**{field:value}).checked()
        for key in ('scope','parameters'):
            bad=copy.deepcopy(getattr(r,key));bad['unauthorized']=True
            with self.assertRaises(LabError):replace(r,**{key:bad}).checked()
        for key in ('script','paths','permissions','accept','_adapter'):
            with self.assertRaises(LabError):parse_request({**r.data(),key:True})

    def test_authority_revision_expiry_and_replay(self):
        r=self.request()
        with self.assertRaises(LabError):self.store.issue('touge001','model')
        with self.assertRaises(LabError):self.store.claim(replace(r,geometry_revision='c'*64))
        with patch('construction.store.time.time',return_value=1e20),self.assertRaises(LabError):self.store.claim(r)
        ident=self.store.claim(r)
        with self.assertRaises(LabError):self.store.claim(r)
        self.store.revoke(r.approval_id)
        with self.assertRaises(LabError):self.store.active(ident)

    def test_concurrent_creation_and_no_acceptance(self):
        r=self.request();ident=self.store.claim(r)
        with self.assertRaises(LabError):self.store.claim(self.request())
        with self.assertRaises(LabError):self.store.transition(ident,'accepted')
        with exclusive_lock(self.root/'authority'):
            with self.assertRaises(LabError):
                with exclusive_lock(self.root/'authority'):pass

    @unittest.skipUnless(os.name=='posix','POSIX private-mode check')
    def test_insecure_key_modes_denied(self):
        (self.root/'authority/synthetic.key').chmod(0o644)
        with self.assertRaises(LabError):Store(self.root/'authority')

    @unittest.skipUnless(sys.platform=='linux','Linux parent-death guard only')
    def test_actual_parent_death_kills_worker(self):
        pidfile=self.root/'child.pid'
        child="from mutation.containment import parent_death_guard; import os,time,pathlib,sys; parent_death_guard(); pathlib.Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(30)"
        parent="import subprocess,sys,time,pathlib; p=subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2]],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); deadline=time.time()+5\nwhile not pathlib.Path(sys.argv[2]).exists() and time.time()<deadline: time.sleep(.01)\nassert pathlib.Path(sys.argv[2]).exists()"
        p=subprocess.run([sys.executable,'-c',parent,child,str(pidfile)],cwd=ROOT,capture_output=True,text=True,timeout=8)
        self.assertEqual(p.returncode,0,p.stderr);pid=int(pidfile.read_text())
        for _ in range(100):
            proc=Path(f'/proc/{pid}/stat')
            if not proc.exists() or proc.read_text().split()[2]=='Z':break
            time.sleep(.01)
        else:self.fail('Worker survived orchestration parent death')

class IndependentValidationTests(unittest.TestCase):
    def test_source_attribute_and_protected_object_denials(self):
        from construction.validation import protected_diff
        from construction.plans import scope
        obj={'name':'Protected_Sentinel','mesh':{'vertices':[{'co':[0,0,0]}]},'derived':{}}
        before={'objects':[obj],'materials':[],'collections':[],'scenes':[{'objects':['Protected_Sentinel']}]}
        plan='primitives';req=ConstructionRequest('1'*32,'construction001','a'*64,'b'*64,plan,catalogue()[plan],scope(plan))
        after=copy.deepcopy(before)
        after['objects']+=[{'name':n,'derived':{}} for n in req.scope['create_objects']]
        after['scenes'][0]['objects']+=req.scope['create_objects']
        self.assertEqual(protected_diff(before,after,req),[])
        after['objects'][0]['mesh']['vertices'][0]['co'][2]=.25
        self.assertIn('protected_object:Protected_Sentinel',protected_diff(before,after,req))
        after['objects'].append({'name':'Renamed_Protected'})
        self.assertIn('unexpected_object_inventory',protected_diff(before,after,req))

    def test_analytic_validator_detects_width_bank_and_anchor_error(self):
        from construction.validation import shape_metrics
        p=catalogue()['s_bend'];v,f,stations=strip([Segment(**s) for s in p['segments']],Sampling(**p['sampling']))
        edges=sorted({tuple(sorted((a,b))) for face in f for a,b in zip(face,(*face[1:],face[0]))})
        obj={'mesh':{'vertices':[{'co':list(x)} for x in v],'faces':[{'indices':list(x)} for x in f],
                     'edges':[{'indices':list(x)} for x in edges]},'derived':{'triangles':[None]*(2*len(f))}}
        m,e=shape_metrics(obj,p);self.assertEqual(e,[]);self.assertLess(m['max_chord_error_m'],.025)
        obj['mesh']['vertices'][4]['co'][2]+=.05
        self.assertIn('analytic_station_or_anchor',shape_metrics(obj,p)[1])

    def test_nonfinite_and_recovery_mismatch_denied(self):
        from construction.validation import validate
        with self.assertRaises(LabError):validate({}, {'x':float('nan')})
        self.assertEqual(validate({'x':1},{'x':2})['status'],'failed')

    def test_unknown_append_topology_rejected(self):
        from construction.validation import topology_check
        v,f=seed((0,0,0),0,6,4)
        from bridge.geometry import topology
        e=[[0,1],[1,3],[2,3],[0,2]]
        obj={'mesh':{'vertices':[{'co':x} for x in v],'faces':[{'indices':[0,2,3,1]}],
                     'edges':[{'indices':x} for x in e]},'derived':{'topology':topology(4,e,f),
                      'triangles':[[0,1,3],[0,3,2]],'face_areas':[24.],'triangle_areas':[12.,12.],
                      'face_normals':[[0,0,1]],'triangle_normals':[[0,0,1],[0,0,1]]}}
        self.assertIn('quad_indices',topology_check(obj))

    def test_created_object_world_transform_and_attributes(self):
        from construction.validation import created_object_check
        identity=[[float(i==j) for j in range(4)] for i in range(4)]
        obj={'world_matrix':identity,'properties':{'matrix_basis':identity},'materials':[],'modifiers':[],'mesh':{'uv':[]}}
        self.assertEqual(created_object_check(obj),[])
        obj['world_matrix']=copy.deepcopy(identity);obj['world_matrix'][0][3]=1
        self.assertIn('created_object_transform',created_object_check(obj))
        obj['world_matrix']=identity;obj['modifiers']=[{'type':'SUBSURF'}]
        self.assertIn('unapproved_created_object_attributes',created_object_check(obj))
