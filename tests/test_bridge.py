"""Contract, geometry and real controlled transport tests; not Blender mocks as evidence."""

from dataclasses import asdict
import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bridge.contracts import (FixtureID,InspectionMode,InspectionRequest,Limits,LabError,bounded_hash,
                              bounded_json,encode_report,parse_request,regular_file,request_dict)
from bridge.geometry import bounds,classify,topology
from bridge.host import inspect_fixture,read_config,verify_scripts
from bridge.process import bounded_process
from bridge.validation import qualify_expected,validate_result
from lab.contracts import read_json,workspace_file,write_json
from scripts.inventory_local_addons import inventory


def triangle_result(sha):
    vertices=[[0,0,0],[1,0,0],[0,1,0]]
    edges=[[0,1],[1,2],[2,0]]
    faces=[[0,1,2]]
    derived=topology(3,edges,faces)
    derived.update(local_bounds=[[0,0,0],[1,1,0]],world_bounds=[[0,0,0],[1,1,0]],
                   degenerate_face_candidates=[],missing_material_candidates=[0])
    derived['counts']['triangles']=1
    mesh={'basis':'stored mesh; no evaluated modifiers','vertices':vertices,'edges':edges,'faces':faces,'triangles':[[0,1,2]],'normals':[[0,0,1]],
          'face_areas':[0.5],'material_indices':[0],'uv_layers':[], 'derived':derived}
    result={'schema_version':1,'status':'complete','fixture_id':'road001','mode':'stored','pid':123,
            'source_sha256':sha,'copy_sha256_after':sha,'scene':'Scene','scenes':['Scene'],
            'units':{'system':'METRIC','scale_length':1,'length_unit':'METERS'},'collections':{},
            'limits':asdict(Limits()),'errors':[],'interpretation':{k:'unit test' for k in ('observed','derived','inferred','estimates','uncertain')},
            'objects':[{'id':'object-0000','name':'Test','type':'MESH','classification':classify('Test'),
                        'observed':{'location':[0,0,0],'rotation_euler':[0,0,0],'scale':[1,1,1],
                                    'matrix_world':[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]],'materials':[],'modifiers':[],
                                    'hide_viewport':False,'hide_render':False,'library_linked':False,'collections':[]},
                        'mesh':mesh,'unavailable':['evaluated modifiers']}]}
    return json.loads(json.dumps(result))


class BridgeTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)

    def test_inconsistent_triangle_or_measurement(self):
        for field,value in (("triangles",[[0,0,1]]),("triangles",[[0,2,1]]),("face_areas",[True])):
            result=triangle_result("a"*64)
            result["objects"][0]["mesh"][field]=value
            with self.subTest(field=field,value=value),self.assertRaises(LabError):
                validate_result(result,InspectionRequest(FixtureID.ROAD),"a"*64,Limits())

    def test_typed_requests_and_mutation_denial(self):
        self.assertEqual(request_dict(InspectionRequest(FixtureID.ROAD)),{'fixture_id':'road001','mode':'stored'})
        for request in ({'fixture_id':'road001','mode':'stored'},InspectionRequest('road001'),None):
            with self.assertRaises(LabError): request_dict(request)
        for request in ({'fixture_id':'../project.blend','mode':'stored'}, {'fixture_id':'road001','mode':'save'},
                        {'fixture_id':'road001','mode':'stored','path':'C:/private.blend'},
                        {'fixture_id':'road001','mode':'stored','approval':True},{}):
            with self.assertRaises(LabError): parse_request(request)

    def test_limit_types_and_caps(self):
        for value in (True,0,-1,999999999,float('nan')):
            with self.assertRaises(LabError): Limits(objects=value).validate()

    def test_input_size_regular_file_and_hash(self):
        path=self.root/'file.blend'; path.write_bytes(b'abcd')
        original=bounded_hash(path,4)
        with self.assertRaises(LabError): bounded_hash(path,3)
        path.write_bytes(b'abce')
        self.assertNotEqual(bounded_hash(path,4),original)
        with self.assertRaises(LabError): regular_file(self.root,100)
        if hasattr(os,'mkfifo'):
            fifo=self.root/'fifo'; os.mkfifo(fifo)
            with self.assertRaises(LabError): regular_file(fifo,100)

    def test_link_traversal_and_report_preservation(self):
        path=self.root/'inspection.json'; path.write_text('preserve')
        with self.assertRaises(LabError): workspace_file(self.root,'inspection.json')
        self.assertEqual(path.read_text(),'preserve')
        with self.assertRaises(LabError): regular_file(self.root/'..'/'private.blend',100)
        try: (self.root/'link').symlink_to(path)
        except OSError as exc: self.skipTest(str(exc))
        with self.assertRaises(LabError): regular_file(self.root/'link',100)

    def test_json_and_report_bounds(self):
        path=self.root/'data.json'; path.write_text('{"status": "complete"}')
        with self.assertRaises(LabError): bounded_json(path,2)
        with self.assertRaises(LabError): encode_report({'a':'x'*100},10)
        with self.assertRaises(LabError): encode_report({'a':float('nan')},100)

    def test_independent_defect_topology(self):
        result=topology(8,[[0,1],[1,2],[0,2],[0,3],[1,3],[1,4],[0,4],[5,6]],
                        [[0,1,2],[1,0,3],[0,1,4]])
        self.assertEqual(result['counts'],dict(vertices=8,edges=8,faces=3,boundary_edges=6,interior_edges=0,
                         nonmanifold_edges=1,loose_vertices=1,loose_edges=1,components=3))
        self.assertEqual(result['boundary_branches'],[0,1])
        self.assertEqual(result['loose_vertex_indices'],[7])
        self.assertEqual(result['nonmanifold_pairs'],[(0,1)])

    def test_open_quad_is_not_defective(self):
        result=topology(4,[[0,1],[1,2],[2,3],[3,0]],[[0,1,2,3]])
        self.assertEqual(result['counts']['boundary_edges'],4)
        self.assertEqual(result['counts']['nonmanifold_edges'],0)
        self.assertEqual(len(result['boundary_chains']),1)
        self.assertEqual(result['boundary_chains'][0][0],result['boundary_chains'][0][-1])

    def test_classification_is_inference(self):
        for name,role in [('LAB_VisualRoad_001','visual_road'),('1ROAD_PHYSICSROAD_001','physics_road'),
                          ('1ROAD_Gutter_001','gutter'),('1WALL_LABWall_001','wall'),('1GRASS_LABTerrain_001','terrain'),('ROAD','unknown')]:
            self.assertEqual(classify(name),{'role':role,'basis':'naming_inference','verified_function':False})

    def test_result_validation_and_contradictions(self):
        sha='a'*64; request=InspectionRequest(FixtureID.ROAD)
        base=triangle_result(sha)
        validate_result(base,request,sha,Limits())
        edits=[lambda d:d.update(status='failed'),lambda d:d.update(errors=['failure']),
               lambda d:d.update(source_sha256='b'*64),lambda d:d.update(copy_sha256_after='b'*64),
               lambda d:d['objects'][0]['mesh']['derived']['counts'].update(vertices=99),
               lambda d:d['objects'][0]['mesh']['derived'].update(world_bounds=[[0,0,0],[99,99,99]]),
               lambda d:d['objects'][0]['mesh'].update(vertices=[[float('nan'),0,0]]),
               lambda d:d['objects'][0]['mesh'].update(edges=[[0,999]]),
               lambda d:d['objects'][0]['mesh'].update(uv_layers=[{'name':'bad','values':[[0,1]]}]),
               lambda d:d['objects'][0]['observed'].update(matrix_world=[]),
               lambda d:d['objects'][0]['classification'].update(verified_function=True),
               lambda d:d.update(collections={'x':{'objects':['missing'],'children':[]}})]
        for edit in edits:
            data=copy.deepcopy(base); edit(data)
            with self.assertRaises(LabError): validate_result(data,request,sha,Limits())
        with self.assertRaises(LabError): validate_result({},request,sha,Limits())
        with self.assertRaises(LabError): qualify_expected(base,read_json(ROOT/'lab/fixtures/road001.json'),{})

    def test_config_rejects_arbitrary_input_path(self):
        config={'schema_version':1,'fixture_root':str(self.root),'workspace_root':str(self.root),'blender':'unused',
                'limits':asdict(Limits()),'fixtures':{f.value:{'filename':f.value+'.blend','sha256':'a'*64} for f in FixtureID}}
        path=self.root/'config.json'; write_json(path,config)
        read_config(path)
        config['fixtures']['road001']['filename']='../production.blend'
        path.write_text(json.dumps(config))
        with self.assertRaises(LabError): read_config(path)

    def test_modified_source_denied_before_process(self):
        config={'schema_version':1,'fixture_root':str(self.root),'workspace_root':str(self.root),'blender':str(Path(sys.executable)),
                'limits':asdict(Limits()),'fixtures':{f.value:{'filename':f.value+'.blend','sha256':'a'*64} for f in FixtureID}}
        (self.root/'road001.blend').write_bytes(b'modified synthetic test double')
        path=self.root/'config.json'; write_json(path,config)
        with patch('bridge.host.check_executable',return_value=Path(sys.executable)), patch('bridge.host.bounded_process') as process:
            with self.assertRaisesRegex(LabError,'hash mismatch'): inspect_fixture(path,InspectionRequest(FixtureID.ROAD))
            process.assert_not_called()

    def test_source_corruption_is_critical_even_on_worker_failure(self):
        source=self.root/'road001.blend'; source.write_bytes(b'synthetic unit-only fixture')
        sha=bounded_hash(source,100)
        config={'schema_version':1,'fixture_root':str(self.root),'workspace_root':str(self.root),'blender':str(Path(sys.executable)),
                'limits':asdict(Limits()),'fixtures':{f.value:{'filename':f.value+'.blend','sha256':sha} for f in FixtureID}}
        path=self.root/'config.json'; write_json(path,config)
        def corrupt(*args,**kwargs):
            source.write_bytes(b'changed')
            return {'returncode':17,'failure':None,'stdout':'','stderr':''}
        with patch('bridge.host.check_executable',return_value=Path(sys.executable)),patch('bridge.host.bounded_process',side_effect=corrupt):
            with self.assertRaisesRegex(LabError,'CRITICAL') as caught: inspect_fixture(path,InspectionRequest(FixtureID.ROAD))
        self.assertEqual(read_json(caught.exception.workspace/'audit.json')['status'],'failed')

    def test_real_controlled_output_limit(self):
        result=bounded_process([sys.executable,'-c',"import sys,time;sys.stdout.write('x'*200000);sys.stdout.flush();time.sleep(5)"],
                               cwd=self.root,env=os.environ.copy(),timeout=3,output_limit=1000)
        self.assertEqual(result['failure'],'output_limit')
        self.assertLessEqual(result['captured_bytes'],1000)

    def test_real_controlled_timeout_and_descendant_cleanup(self):
        code="import subprocess,sys,time;p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)']);print(p.pid,flush=True);time.sleep(30)"
        result=bounded_process([sys.executable,'-c',code],cwd=self.root,env=os.environ.copy(),timeout=1,output_limit=1000)
        self.assertEqual(result['failure'],'timeout')
        self.assertIn('group' if os.name=='posix' else 'taskkill',result['cleanup'])
        if sys.platform.startswith('linux'):
            child=int(result['stdout'].strip())
            status=Path(f'/proc/{child}/status')
            self.assertTrue(not status.exists() or '\nState:\tZ' in status.read_text())

    def test_real_controlled_report_size_limit(self):
        report=self.root/'inspection.json'
        result=bounded_process([sys.executable,'-c',"from pathlib import Path;Path('inspection.json').write_text('x'*10000)"],
                               cwd=self.root,env=os.environ.copy(),timeout=3,output_limit=1000,
                               report_path=report,report_limit=100)
        self.assertEqual(result['failure'],'report_limit')

    def test_addon_inventory_does_not_execute(self):
        addon=self.root/'example.py'
        addon.write_text("bl_info={'name':'Synthetic','version':(1,0),'author':'Test'}\nraise RuntimeError('must not run')\n")
        data=inventory([self.root])
        self.assertEqual(data['addons'][0]['metadata']['name'],'Synthetic')
        self.assertEqual(data['addons'][0]['status'],'metadata only; never imported')


if __name__=='__main__': unittest.main()
