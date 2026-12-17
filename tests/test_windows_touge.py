"""Offline snapshots only. No process or journal authority."""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from bridge.contracts import LabError
from construction import geometry, plans, validation
from construction.contracts import ConstructionRequest
from lab import windows_touge as gate
from mutation.contracts import revision
from tests.test_visual_source import fixture, strip


def road(points):
    obj = strip("Protected_Road", points)
    obj.update(properties=dict(dimensions=[4, 6, 0], hide_render=False,
                               hide_viewport=False, visible_camera=True),
               custom={}, world_matrix=[[float(i == j) for j in range(4)] for i in range(4)], collections=[], materials=[], modifiers=[])
    obj["mesh"].update(name="Protected_Road_Mesh", properties={}, custom={}, uv=[], attributes=[])
    for group in ("vertices", "edges", "faces"):
        for element in obj["mesh"][group]:
            element["properties"] = dict(hide=False)
    obj["derived"]["triangles"] = [
        tri for f in obj["mesh"]["faces"] for a,b,c,d in [f["indices"]]
        for tri in ([a,b,c], [a,c,d])]
    return obj


class Touge(unittest.TestCase):
    def setUp(self):
        platform = patch.object(validation, "sys", SimpleNamespace(platform="win32"))
        platform.start()
        self.addCleanup(platform.stop)
        self.before = b = fixture(validation, True)
        b["collections"] = []
        b["materials"][0]["properties"]["use_fake_user"] = False
        b["materials"].insert(0, dict(name="Material", properties=dict(use_fake_user=True)))
        self.index = i = [o["name"] for o in b["objects"]].index("Protected_Road")
        seam = validation.xyz(b["objects"][i])
        b["objects"][i] = road(seam)
        self.req = self.request("touge001")
        self.ids = dict(create=21, source=22, mutate=23, candidate=24)
        self.after = deepcopy(b)
        p = self.req.parameters
        v, _, _ = geometry.strip([geometry.Segment(**s) for s in p["segments"]],
                                 geometry.Sampling(**p["sampling"]), p["origin"], p["heading"])
        self.after["objects"][i] = road(deepcopy(seam) + [list(x) for x in v[2:]])

    def request(self, name):
        return ConstructionRequest("1"*32, "construction001", "a"*64,
                                   revision(self.before), name, plans.catalogue()[name],
                                   plans.scope(name)).checked()

    def check(self):
        report = validation.validate(self.before, self.after, self.req)
        return gate.candidate(self.before, self.after, self.req,
                              dict(report, pid=24, input_sha256="b"*64),
                              self.ids, "a"*64, "b"*64)

    def test_numeric_road_evidence(self):
        for snapshot in (self.before, self.after):
            for key, bad in (("face_areas", True), ("triangle_areas", "1"),
                             ("triangle_normals", [0, 0, True]),
                             ("face_normals", [0, 0, 1, 0]),
                             ("face_normals", [float("inf"), 0, 1]),
                             ("triangle_normals", [10**400, 0, 1])):
                with self.subTest(key=key, bad=bad):
                    altered = deepcopy(snapshot)
                    altered["objects"][self.index]["derived"][key][-1] = bad
                    with self.assertRaises(LabError):
                        gate._road(altered)
            for key, value in (("components", True), ("loose_edges", False), ("faces", -1)):
                with self.subTest(key=key):
                    altered = deepcopy(snapshot)
                    altered["objects"][self.index]["derived"]["topology"]["counts"][key] = value
                    with self.assertRaises(LabError):
                        gate._road(altered)
            altered = deepcopy(snapshot)
            altered["objects"][self.index]["mesh"]["vertices"][0]["co"][0] = False
            with self.assertRaises(LabError):
                gate._road(altered)

    def test_fixed_append(self):
        self.assertEqual(self.check()["metrics"]["quads"], 121)

    def test_plan_and_digest(self):
        job = dict(request=self.req.data(), input_sha256="a"*64)
        self.assertEqual(gate.decode(job), self.req)
        for bad in (dict(job, path="other"), dict(job, input_sha256="c"*64),
                    dict(job, request=self.request("primitives").data())):
            with self.assertRaises(LabError):
                gate.decode(bad)

    def test_visibility_before_registration(self):
        target = self.before["objects"][self.index]
        for name, value in (("hide_render", True), ("hide_viewport", True),
                            ("visible_camera", False), ("hide_render", 0)):
            with patch.dict(target["properties"], {name: value}):
                report = validation.qualify_source(self.before)
                with self.assertRaises(LabError):
                    gate.source(self.before, dict(report, pid=22, input_sha256="a"*64),
                                22, "a"*64)

    def test_reused_process(self):
        self.ids["mutate"] = 22
        with self.assertRaises(LabError):
            self.check()

    def test_changed_seam(self):
        self.after["objects"][self.index]["mesh"]["vertices"][0]["co"][2] += .25
        with self.assertRaises(LabError):
            self.check()

    def test_truncated_summary(self):
        self.after["objects"][self.index]["derived"]["triangle_areas"].pop()
        with self.assertRaises(LabError):
            self.check()

    def test_wrong_edges(self):
        edges = self.after["objects"][self.index]["mesh"]["edges"]
        edges[-1] = edges[-2]
        with self.assertRaises(LabError):
            self.check()

    def test_consumed_checkpoint_binding(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from construction.store import Store
        from construction.contracts import parse_request

        with TemporaryDirectory() as tmp:
            store = Store.create(Path(tmp).resolve() / "authority")
            store.register("construction001", dict(sha256="a"*64, revision=revision(self.before),
                                                   snapshot_sha256="d"*64))
            req = parse_request(store.issue("touge001", "SYNTHETIC_ENGINEER_ENG005"))
            tx = store.claim(req)
            job = dict(request=req.data(), input_sha256="a"*64)
            with self.assertRaises(LabError):
                gate.match_checkpoint(store, tx, job, "a"*64)
            store.transition(tx, "checkpoint_verified", source_sha256="a"*64,
                             checkpoint_sha256="a"*64)
            store.transition(tx, "executing")
            self.assertEqual(gate.match_checkpoint(store, tx, job, "a"*64), req)
            with self.assertRaises(LabError):
                gate.match_checkpoint(store, tx, job, "c"*64)
            with self.assertRaises(LabError):
                gate.match_checkpoint(store, tx, dict(job, request=self.req.data()), "a"*64)
            store.transition(tx, "failed", failure="end of synthetic test")
            with self.assertRaises(LabError):
                gate.match_checkpoint(store, tx, job, "a"*64)

    def test_worker_refuses_before_open(self):
        import sys
        from unittest.mock import Mock
        from lab import windows_touge_worker as worker
        common, operations, sentinel = Mock(), Mock(), Mock()
        modules = {"mutation.blender.common": common,
                   "construction.blender.operations": operations,
                   "construction.blender.sentinel": sentinel}
        with patch.dict(sys.modules, modules), patch.object(worker, "sys", SimpleNamespace(platform="win32")):
            common.job.return_value = ("case", dict(request=self.request("primitives").data(),
                                                     input_sha256="a"*64))
            with self.assertRaises(LabError):
                worker.construct()
            common.open_input.assert_not_called()
            operations.apply.assert_not_called()
            sentinel.save_construction.assert_not_called()
            data = dict(request=self.req.data(), input_sha256="a"*64)
            common.job.return_value = ("case", data)
            worker.construct()
            common.open_input.assert_called_once_with("case", data)
            operations.apply.assert_called_once_with(self.req)
            sentinel.save_construction.assert_called_once_with("case", creating=False)

    def test_registration_binding(self):
        target = self.before["objects"][self.index]
        def verify():
            report = validation.qualify_source(self.before)
            gate.source(self.before, dict(report, pid=22, input_sha256="a"*64), 22, "a"*64)
        verify()
        for key, value in ((0, -1.), (3, 100.), (0, True)):
            matrix = deepcopy(target["world_matrix"])
            matrix[0][key] = value
            with patch.dict(target, world_matrix=matrix), self.assertRaises(LabError):
                verify()
        with patch.dict(target["mesh"], name="Road"), self.assertRaises(LabError):
            verify()
        with patch.dict(target), self.assertRaises(LabError):
            del target["world_matrix"]
            verify()

    def test_hidden_append(self):
        mesh = self.after["objects"][self.index]["mesh"]
        for group in ("vertices", "edges", "faces"):
            with self.subTest(group=group), patch.dict(mesh[group][-1]["properties"], hide=True):
                with self.assertRaises(LabError):
                    self.check()

    def test_boolean_edge(self):
        self.after["objects"][self.index]["mesh"]["edges"][0]["indices"] = [0, True]
        with self.assertRaises(LabError):
            self.check()

    def test_receipt_substitution(self):
        report = dict(validation.validate(self.before, self.after, self.req),
                      pid=24, input_sha256="b"*64)
        for pid, claimed, actual in ((25, "b", "b"), (24, "c", "b"), (24, "a", "a")):
            with self.subTest(pid=pid, claimed=claimed), self.assertRaises(LabError):
                gate.candidate(self.before, self.after, self.req,
                               dict(report, pid=pid, input_sha256=claimed*64),
                               self.ids, "a"*64, actual*64)
