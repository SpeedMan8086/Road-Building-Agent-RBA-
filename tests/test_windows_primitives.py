"""Offline ENG-005 primitive adapter. No native process launch or actual .blend."""
from copy import deepcopy
import importlib.util
from pathlib import Path
import math
import struct
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from bridge.contracts import LabError
from construction import validation, host
from construction.blender import sentinel
from construction.contracts import parse_request
from lab import windows_primitives as profile
from lab.contracts import digest
from mutation.contracts import revision
from mutation.storage import write
from tests.test_visual_source import fixture, strip


class PrimitiveProfile(unittest.TestCase):
    def test_complete_initial_strips(self):
        from boundary import validation as boundary
        for module in (validation, boundary):
            for windows in (False, True):
                with patch.object(validation, "sys", SimpleNamespace(platform="win32" if windows else "linux")):
                    source = fixture(module, windows)
                    self.assertEqual(module.qualify_source(source)["status"], "passed")
                    for i, obj in enumerate(source["objects"]):
                        if obj["name"] == "Protected_Sentinel":
                            continue
                        pts = validation.xyz(obj)
                        edits = [pts + [[13,1,1],[13,-1,1]], [[*pts[0][:2],pts[0][2]+.25]] + pts[1:]]
                        if len(pts)>4:
                            edits.append(pts[:-2])
                        for changed in edits:
                            altered = deepcopy(source)
                            altered["objects"][i] = strip(obj["name"],changed)
                            with self.subTest(module=module.__name__, windows=windows, name=obj["name"], count=len(changed)):
                                with self.assertRaises(LabError):
                                    module.qualify_source(altered)

    def test_strict_logs(self):
        work = Path("synthetic stage")
        read = f'00:00.500  blend            | Read blend: "{work / "input.blend"}"\n'
        save = 'Info: Saved as "candidate.blend"\r\n'
        for step, lines in zip(profile.STEPS, [save, read, read+save, read], strict=True):
            raw = (lines + profile.BANNER).encode()
            profile.transcript(step, work, 0, raw)
            for bad, code in [(raw, False), (raw,17), (raw+b"\n",0), (b"Warning\n"+raw,0),
                              (profile.BANNER.encode(),0), (raw.replace(b"blend",b"other"),0)]:
                with self.assertRaises(LabError):
                    profile.transcript(step, work, code, bad)

    def test_writer_contract(self):
        bpy = Mock()
        stock = SimpleNamespace(name="Material", use_fake_user=False)
        guard = SimpleNamespace(name="Sentinel_Material", use_fake_user=False)
        bpy.data.materials = [stock,guard]
        def save(*,filepath,check_existing):
            self.assertTrue(check_existing)
            self.assertEqual(Path(filepath).name, "candidate.blend")
            Path(filepath).write_bytes(b"simulated")
            return {"FINISHED"}
        bpy.ops.wm.save_as_mainfile.side_effect = save
        with patch.dict(sys.modules, {"bpy":bpy}), patch.object(sentinel,"sys",SimpleNamespace(platform="win32")):
            for creating in (True,False):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp).resolve()
                    sentinel.save_construction(root, creating=creating)
                    self.assertTrue(stock.use_fake_user)
                    self.assertFalse(guard.use_fake_user)
                    with self.assertRaises(LabError):
                        sentinel.save_construction(root, creating=creating)
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                stock.use_fake_user = False
                with self.assertRaises(LabError):
                    sentinel.save_construction(root, creating=False)
                self.assertFalse(stock.use_fake_user)
                bpy.ops.wm.save_as_mainfile.side_effect = None
                bpy.ops.wm.save_as_mainfile.return_value = {"CANCELLED"}
                with self.assertRaises(LabError):
                    sentinel.save_construction(root, creating=True)
            bpy.data.libraries.write.assert_not_called()
            with patch.object(sentinel, "sys", SimpleNamespace(platform="linux")), patch("mutation.blender.common.save") as old:
                sentinel.save_construction(root, creating=True)
                old.assert_called_once_with(root)

    def test_signed_primitive_plan(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(validation,"sys",SimpleNamespace(platform="win32")):
            root = Path(tmp).resolve()
            (root/"sources").mkdir()
            (root/"transactions").mkdir()
            path = root/"sources/construction001.blend"
            path.write_bytes(b"synthetic source")
            h = digest(path)
            before = fixture(validation, True)
            before["materials"][0]["properties"]["use_fake_user"] = False
            before["materials"].insert(0,dict(name="Material",properties=dict(use_fake_user=True)))
            before["collections"] = []
            pids = dict(zip(profile.STEPS, range(10,14), strict=True))
            oracle = validation.qualify_source(before)
            report = dict(oracle,pid=11,input_sha256=h)
            rev = profile.source(before,report,11,h)
            with self.assertRaises(LabError):
                profile.source(before,report,12,h)
            db = host.Store.create(root/"authority")
            snap = root/"sources/construction001.json"
            write(snap,before)
            db.register("construction001",dict(sha256=h,revision=rev,snapshot_sha256=digest(snap)))
            request = parse_request(db.issue("primitives","SYNTHETIC_ENGINEER_ENG005"))
            after = deepcopy(before)
            def install(name, vertices, faces):
                # Use the real deterministic algorithms. Model only the storage and topology summary.
                coords = [[struct.unpack("f",struct.pack("f",x))[0] for x in row] for row in vertices]
                obj = strip(name,coords)
                self.assertEqual([f["indices"] for f in obj["mesh"]["faces"]], [list(f) for f in faces])
                triangles = [tri for a,b,c,d in faces for tri in ([a,b,c],[a,c,d])]
                areas, normals = [], []
                for a,b,c in triangles:
                    u = [x-y for x,y in zip(coords[b],coords[a])]
                    v = [x-y for x,y in zip(coords[c],coords[a])]
                    cross = [u[j]*v[k]-u[k]*v[j] for j,k in ((1,2),(2,0),(0,1))]
                    length = math.hypot(*cross)
                    self.assertGreater(cross[2],0)
                    areas.append(length/2)
                    normals.append([x/length for x in cross])
                obj["derived"].update(triangles=triangles,triangle_areas=areas,triangle_normals=normals)
                eye = [[float(i==j) for j in range(4)] for i in range(4)]
                obj.update(world_matrix=eye,properties=dict(matrix_basis=eye),materials=[],modifiers=[])
                obj["mesh"]["uv"] = []
                after["objects"].append(obj)
                after["scenes"][0]["objects"].append(name)
                return SimpleNamespace()
            spec = importlib.util.spec_from_file_location("primitive_ops",host.ROOT/"construction/blender/operations.py")
            module = importlib.util.module_from_spec(spec)
            with patch.dict(sys.modules, {"bpy":SimpleNamespace()}):
                spec.loader.exec_module(module)
            proxies = {}
            def capture(name, vertices, faces):
                proxies[name] = install(name, vertices, faces)
                return proxies[name]
            with patch.object(module,"install",capture):
                module.apply(request)
            for obj in after["objects"]:
                if obj["name"] in proxies:
                    obj["properties"].update(vars(proxies[obj["name"]]))
            from tests.test_primitive_launch import exercise
            exercise(self,before,after)
            measured = validation.validate(before,after,request)
            self.assertEqual(measured["errors"], [])
            self.assertEqual(len(measured["metrics"]),11)
            candidate = root/"candidate.blend"
            candidate.write_bytes(b"synthetic candidate")
            ch = digest(candidate)
            confirmed = dict(measured,pid=13,input_sha256=ch)
            for key, value in (("hide_render",True),("hide_viewport",True),("visible_camera",False)):
                out = deepcopy(after)
                out["objects"][-1]["properties"][key] = value
                rec = dict(validation.validate(before,out,request),pid=13,input_sha256=ch)
                self.assertEqual(rec["errors"],["primitive_visibility:"+out["objects"][-1]["name"]])
                with self.subTest(visibility=key), self.assertRaises(LabError):
                    profile.candidate(before,out,request,rec,pids,h,ch)
            for case in ("reuse","wrong_hash","missing","locked","material","tamper","missing_scene_member","reversed","duplicate"):
                out, rec, ids = deepcopy(after), deepcopy(confirmed), dict(pids)
                if case=="reuse": ids["candidate"] = 12
                if case=="wrong_hash": rec["input_sha256"] = h
                if case=="missing": out["objects"].pop()
                if case=="locked": out["objects"][0]["mesh"]["vertices"][0]["co"][2] = .25
                if case=="material": out["materials"][0]["properties"]["use_fake_user"] = False
                if case=="tamper": out["objects"][-1]["mesh"]["vertices"][0]["co"][0] += 1
                if case=="missing_scene_member": out["scenes"][0]["objects"].pop()
                if case=="reversed":
                    out["objects"][-1]["derived"]["triangles"][0].reverse()
                    rec.update(validation.validate(before,out,request))
                if case=="duplicate": out["objects"].append(deepcopy(out["objects"][0]))
                with self.subTest(case=case), self.assertRaises(LabError):
                    profile.candidate(before,out,request,rec,ids,h,ch)
            def simulate(folder,kind,job,source,baseline=None,timeout=60):
                folder.mkdir()
                if kind=="mutate":
                    self.assertEqual(parse_request(job["request"]),request)
                    self.assertEqual(digest(source),h)
                    (folder/"candidate.blend").write_bytes(candidate.read_bytes())
                    return dict(pid=12,returncode=0,failure=None)
                self.assertEqual(kind,"inspect")
                self.assertEqual(job["mode"],"candidate")
                self.assertEqual(digest(source),ch)
                profile.candidate(baseline,after,request,confirmed,pids,h,ch)
                write(folder/"snapshot.json",after)
                write(folder/"validation.json",confirmed)
                return dict(pid=13,returncode=0,failure=None)
            with patch.object(host,"stage",simulate):
                result = host.execute(root,request)
                self.assertEqual(result["state"],"awaiting_review")
                self.assertEqual(result["evidence"]["checkpoint_sha256"],h)
                self.assertEqual(result["evidence"]["candidate_sha256"],ch)
                with self.assertRaises(LabError):
                    host.execute(root,request)
            self.assertEqual(digest(path),h)
            self.assertFalse(db.unfinished())
