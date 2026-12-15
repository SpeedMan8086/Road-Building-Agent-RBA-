"""Host/unit tests. Actual Blender qualification is scripts/check_mutation.py."""
import copy
from contextlib import closing
from dataclasses import replace
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from bridge.contracts import LabError, bounded_hash
from bridge.geometry import topology
from bridge.process import bounded_process
from mutation.contracts import MutationRequest, parse_request, revision, LIMITS
from mutation.store import Store, exclusive_lock
from mutation.storage import copy as exclusive_copy, check_storage, write
from mutation.validation import validate, qualify_source

ROOT=Path(__file__).resolve().parents[1]


def snapshot():
    f=json.loads((ROOT/'lab/fixtures/road001.json').read_text())
    e=json.loads((ROOT/'mutation/fixtures/span_expected.json').read_text())
    vs=f['expected_vertices'];edges=e['canonical_edges'];faces=f['expected_faces']
    return {'scenes':[{'units':e['units']}], 'collections':[], 'materials':[], 'objects':[
        {'name':'RBA_LAB_Road_001','properties':{'location':[0,0,0],'rotation_euler':[0,0,0],'scale':[1,1,1]},
         'mesh':{'vertices':[{'co':v} for v in vs],'edges':[{'indices':v} for v in edges],
                 'faces':[{'indices':v} for v in faces],'uv':[]},
         'derived':{'topology':topology(22,edges,faces),'triangles':[t for a,b,c,d in faces for t in ([a,b,c],[a,c,d])],
                    'face_areas':[1]*10,'triangle_areas':[1]*20,
                    'face_normals':[[0,0,1]]*10,'triangle_normals':[[0,0,1]]*20}}]}


class AuthorizationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.store=Store.create(self.root/'authority')
        self.store.register('road001',{'sha256':'a'*64,'revision':'b'*64})

    def request(self):
        return parse_request(self.store.issue('road001','SYNTHETIC_ENGINEER_ENG004'))

    def test_typed_contract_and_unknown_fields(self):
        r=self.request();self.assertEqual(parse_request(r.data()),r)
        for field,value in [('object_id','Other'),('operation','save'),('fixture_id','production'),
                            ('stations',(0,)),('spans_m',(6.7,float('nan'),6.8)),('schema_version',True),
                            ('source_sha256','../file'),('approval_id','../file')]:
            with self.subTest(field=field),self.assertRaises(LabError):replace(r,**{field:value}).checked()
        for key in ['path','code','permissions','save','fault']:
            with self.assertRaises(LabError):parse_request({**r.data(),key:'unrestricted'})
        with self.assertRaises(LabError):self.store.claim(r.data())

    def test_missing_approval_and_separate_issuer(self):
        with self.assertRaises(LabError):self.store.claim(MutationRequest('1'*32,'road001','a'*64,'b'*64))
        for who in ['CEO','agent','',None]:
            with self.assertRaises(LabError):self.store.issue('road001',who)
        for ttl in [0,-1,3601,True]:
            with self.assertRaises(LabError):self.store.issue('road001','SYNTHETIC_ENGINEER_ENG004',ttl)

    def test_wrong_revision_hash_parameters(self):
        r=self.request()
        for key in ['source_sha256','geometry_revision']:
            with self.assertRaises(LabError):self.store.claim(replace(r,**{key:'c'*64}))
        with self.assertRaises(LabError):self.store.claim(replace(r,spans_m=(6.7,7.3,6.8)))

    def test_expired_revoked_and_replay_persist(self):
        r=self.request()
        with patch('mutation.store.time.time',return_value=1e20),self.assertRaises(LabError):self.store.claim(r)
        self.store.revoke(r.approval_id)
        with self.assertRaises(LabError):self.store.claim(r)
        r=self.request();ident=self.store.claim(r)
        with self.assertRaises(LabError):Store(self.root/'authority').claim(r)
        self.assertEqual(Store(self.root/'authority').active(ident)['state'],'authorized')
        self.store.revoke(r.approval_id)
        with self.assertRaises(LabError):self.store.active(ident)

    def test_signed_record_and_key_tampering(self):
        r=self.request()
        with closing(sqlite3.connect(self.root/'authority/journal.sqlite')) as db, db:
            db.execute("UPDATE records SET payload='{}' WHERE kind='approval'")
        with self.assertRaises(LabError):self.store.claim(r)
        p=self.root/'authority/synthetic.key';p.write_bytes(b'x'*32)
        with self.assertRaises(LabError):Store(p.parent).read('fixture','road001')

    def test_journal_history_tamper(self):
        self.request()
        with closing(sqlite3.connect(self.root/'authority/journal.sqlite')) as db, db:db.execute('DELETE FROM events WHERE seq=2')
        with self.assertRaises(LabError):self.store.read('fixture','road001')

    def test_concurrent_claim_and_lock(self):
        a,b=self.request(),self.request();self.store.claim(a)
        with self.assertRaises(LabError):Store(self.root/'authority').claim(b)
        with exclusive_lock(self.root/'authority'):
            with self.assertRaises(LabError):
                with exclusive_lock(self.root/'authority'):pass

    def test_invalid_transition_no_self_acceptance(self):
        ident=self.store.claim(self.request())
        for state in ['accepted','awaiting_review','recovery_verified','executing']:
            with self.assertRaises(LabError):self.store.transition(ident,state)
        self.store.transition(ident,'checkpoint_verified')
        self.store.transition(ident,'executing')
        self.store.transition(ident,'candidate_saved')
        self.store.transition(ident,'independently_validated')
        self.store.transition(ident,'awaiting_review')
        with self.assertRaises(LabError):self.store.transition(ident,'accepted')

    def test_restart_preserves_unfinished_and_consumption(self):
        ident=self.store.claim(self.request());self.store.transition(ident,'checkpoint_verified')
        other=Store(self.root/'authority')
        self.assertEqual(other.unfinished()[0]['id'],ident)
        other.transition(ident,'failed',failure='unit simulated host stop')
        other.transition(ident,'recovery_verified',recovered_sha256='a'*64)
        self.assertEqual(other.unfinished(),[])


class MutationValidationTests(unittest.TestCase):
    def test_coverage_and_scene_required(self):
        for tris in ([[0,1,3]]*20, [[0,1,3],[0,1,2]], [[0,1,3],[2,3,0]], [[0,1,4],[0,3,2]]):
            source=snapshot()
            source['objects'][0]['derived']['triangles'][:len(tris)]=tris
            with self.subTest(tris=tris),self.assertRaises(LabError):
                qualify_source(source,False)
        for scenes in ([],[{'units':{'system':'METRIC','scale_length':True,'length_unit':'METERS'}}]):
            source=snapshot()
            source['scenes']=scenes
            with self.subTest(scenes=scenes),self.assertRaises(LabError):
                qualify_source(source,False)
        source=snapshot()
        source['objects'][0]['derived']['triangles'][:2]=[[1,3,2],[2,0,1]]
        self.assertEqual(qualify_source(source,False)['status'],'passed')

    def test_reopen_evidence_must_be_complete(self):
        source=snapshot()
        for key in ("face_areas","triangle_areas","face_normals","triangle_normals"):
            for change in ("empty","truncated","extra","wrong_type"):
                after=copy.deepcopy(source)
                data=after["objects"][0]["derived"][key]
                if change=="empty":data.clear()
                elif change=="truncated":data.pop()
                elif change=="extra":data.append(data[0])
                else:data[0]=[0,0,True] if key.endswith("normals") else True
                with self.subTest(key=key,change=change):
                    self.assertIn(key,validate(source,after,changed=False)["errors"])

    def test_reopen_indices_and_coordinates(self):
        for indices in ([0,0,1],[0,1,22],[0,1,False],[0,1,2,3]):
            source=snapshot()
            source["objects"][0]["derived"]["triangles"][0]=indices
            with self.subTest(indices=indices),self.assertRaises(LabError):
                qualify_source(source,False)
        for point in ([0,2.9,0,1],[False,2.9,0]):
            source=snapshot()
            source["objects"][0]["mesh"]["vertices"][0]["co"]=point
            with self.subTest(point=point),self.assertRaises(LabError):
                qualify_source(source,False)

    def test_independent_numeric_oracle(self):
        b=snapshot();a=copy.deepcopy(b)
        expected=json.loads((ROOT/'mutation/fixtures/span_expected.json').read_text())
        for i in range(8,14):a['objects'][0]['mesh']['vertices'][i]['co'][1]=expected['expected_vertices'][i][1]
        r=validate(b,a,changed=True);self.assertEqual(r['errors'],[])
        self.assertNotEqual(r['measurements'][4]['before_crossfall_degrees'],r['measurements'][4]['after_crossfall_degrees'])

    def test_protected_vertices_axes_topology_metadata(self):
        b=snapshot()
        for mutation in ['vertex','z','edge','face','uv','material','material_assignment','transform','collection','object']:
            a=copy.deepcopy(b)
            o=a['objects'][0]
            if mutation=='vertex':o['mesh']['vertices'][0]['co'][1]+=.1
            elif mutation=='z':o['mesh']['vertices'][8]['co'][2]+=.1
            elif mutation=='edge':o['mesh']['edges'][0]['indices']=[0,2]
            elif mutation=='face':o['mesh']['faces'][0]['indices']=[0,2,3,1]
            elif mutation=='uv':o['mesh']['uv']=[{'values':[[.5,.5]]}]
            elif mutation=='material':a['materials']=['unauthorized']
            elif mutation=='material_assignment':o['mesh']['faces'][0]['material_index']=1
            elif mutation=='transform':o['properties']['location'][0]=1
            elif mutation=='collection':a['collections']=['unauthorized']
            else:a['objects'].append(copy.deepcopy(o))
            with self.subTest(mutation=mutation):self.assertEqual(validate(b,a,changed=False)['status'],'failed')

    def test_nonfinite_malformed_and_normal_failure(self):
        b=snapshot();a=copy.deepcopy(b);a['objects'][0]['mesh']['vertices'][0]['co'][0]=float('inf')
        with self.assertRaises(LabError):validate(b,a,changed=False)
        with self.assertRaises(LabError):validate(b,{},changed=False)
        a=copy.deepcopy(b);a['objects'][0]['derived']['triangle_normals'][0]=[0,0,-1]
        self.assertIn('triangle_normals',validate(b,a,changed=False)['errors'])

    def test_source_oracle_and_recovery_exactness(self):
        b=snapshot();self.assertEqual(qualify_source(b,False)['status'],'passed')
        self.assertEqual(validate(b,b,changed=False)['before_revision'],revision(b))
        a=copy.deepcopy(b);a['objects'][0]['mesh']['vertices'][4]['co'][0]+=1e-7
        self.assertEqual(validate(b,a,changed=False)['status'],'failed')


class MutationStorageTests(unittest.TestCase):
    def test_exclusive_checkpoint_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/'source';source.write_bytes(b'known')
            sha=bounded_hash(source,100);dest=root/'checkpoint'
            exclusive_copy(source,dest,sha);self.assertEqual(dest.read_bytes(),b'known')
            with self.assertRaises(FileExistsError):exclusive_copy(source,dest,sha)
            with self.assertRaises(LabError):exclusive_copy(source,root/'wrong','0'*64)
            with self.assertRaises(LabError):exclusive_copy(source,root/'..'/'escape',sha)

    def test_workspace_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'file').write_bytes(b'0123456789')
            with self.assertRaises(LabError):check_storage(root,9)
            self.assertEqual(check_storage(root,10),10)

    def test_workspace_symlink_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'file').write_bytes(b'0123456789')
            try:
                (root/'link').symlink_to(root/'file')
            except OSError as exc:
                if os.name == 'nt' and exc.winerror == 1314:
                    self.skipTest('Windows symlink privilege unavailable (1314)')
                raise
            with self.assertRaises(LabError):check_storage(root)

    def test_existing_report_and_nonfinite(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'r.json';write(p,{'ok':True})
            with self.assertRaises(FileExistsError):write(p,{})
            with self.assertRaises(LabError):write(Path(tmp)/'bad.json',{'x':float('nan')})

    def test_real_subprocess_storage_monitor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=bounded_process([sys.executable,'-c',"from pathlib import Path; import time; Path('large').write_bytes(b'x'*2048); time.sleep(10)"],
                              cwd=root,env=os.environ.copy(),timeout=3,output_limit=1000,storage_root=root,storage_limit=1024)
            self.assertEqual(p['failure'],'storage_limit')
            self.assertNotEqual(p['returncode'],0)

    @unittest.skipUnless(sys.platform=='linux','Linux seccomp/resource qualification only')
    def test_actual_seccomp_network_and_process_group_denial(self):
        code="""from mutation.containment import restrict
import socket,os,errno,resource
restrict()
for call in (socket.socket,os.setsid):
 try: call()
 except PermissionError as e: assert e.errno==errno.EPERM
 else: raise AssertionError('containment failed')
assert resource.getrlimit(resource.RLIMIT_FSIZE)[0]==16*1024*1024
print('contained')
"""
        p=subprocess.run([sys.executable,'-c',code],cwd=ROOT,capture_output=True,text=True,timeout=10)
        self.assertEqual(p.returncode,0,p.stderr);self.assertIn('contained',p.stdout)

class MutationHostIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);(self.root/'sources').mkdir();(self.root/'transactions').mkdir()
        self.s=Store.create(self.root/'authority');self.before=snapshot()
        (self.root/'sources/road001.blend').write_bytes(b'synthetic unit double')
        write(self.root/'sources/road001.json',self.before)
        self.h=bounded_hash(self.root/'sources/road001.blend',100)
        self.s.register('road001',{'sha256':self.h,'revision':revision(self.before),
                                  'snapshot_sha256':bounded_hash(self.root/'sources/road001.json',65536)})

    def test_source_tampering_and_snapshot_tampering(self):
        from mutation.host import inputs
        inputs(self.root,'road001')
        p=self.root/'sources/road001.json';p.write_text('{}')
        with self.assertRaises(LabError):inputs(self.root,'road001')
        (self.root/'sources/road001.blend').write_bytes(b'tampered')
        with self.assertRaises(LabError):inputs(self.root,'road001')

    def test_checkpoint_tampering_blocks_recovery(self):
        from mutation.host import _recover
        req=parse_request(self.s.issue('road001','SYNTHETIC_ENGINEER_ENG004'));ident=self.s.claim(req)
        tx=self.root/'transactions'/ident;tx.mkdir();(tx/'checkpoint.blend').write_bytes(b'tampered')
        t=_recover(self.root,ident)
        self.assertEqual(t['state'],'blocked');self.assertIn('checkpoint mismatch',t['evidence']['recovery_failure'])
        self.assertFalse(list(tx.glob('recovery-*')))

    def test_expiry_between_stages_denied(self):
        r=parse_request(self.s.issue('road001','SYNTHETIC_ENGINEER_ENG004'));ident=self.s.claim(r)
        with patch('mutation.store.time.time',return_value=1e20),self.assertRaises(LabError):
            self.s.transition(ident,'checkpoint_verified')
        self.assertEqual(self.s.read('transaction',ident)['state'],'authorized')

    def test_candidate_tampering_detected_after_verifier_double(self):
        from mutation.host import execute
        req=parse_request(self.s.issue('road001','SYNTHETIC_ENGINEER_ENG004'))
        def fake_stage(root,*args,**kwargs):
            root.mkdir();(root/'candidate.blend').write_bytes(b'candidate')
            return {'returncode':0,'failure':None,'pid':123}
        def fake_inspect(root,source,fixture,mode,baseline):
            if mode=='candidate':source.write_bytes(b'changed after independent verification')
            return {'status':'passed','errors':[]},baseline
        with patch('mutation.host.verify_code',return_value={}),patch('mutation.host.stage',side_effect=fake_stage),patch('mutation.host.inspect',side_effect=fake_inspect):
            result=execute(self.root,req)
        self.assertEqual(result['state'],'recovery_verified')
        self.assertIn('Candidate tampered',result['evidence']['failure'])
        self.assertEqual(result['evidence']['recovered_sha256'],self.h)

    def test_missing_contradictory_verifier_result(self):
        from mutation.host import inspect
        def fake_stage(root,*args,**kwargs):
            root.mkdir();write(root/'validation.json',{'status':'passed','pid':1});write(root/'snapshot.json',self.before)
            return {'failure':None,'returncode':0,'pid':2}
        with patch('mutation.host.stage',side_effect=fake_stage),self.assertRaises(LabError):
            inspect(self.root/'verification',self.root/'sources/road001.blend','road001')
