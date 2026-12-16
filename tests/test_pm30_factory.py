"""Measured Windows factory fixture. Unit doubles only, no Blender launch."""
from types import SimpleNamespace as NS
from unittest import TestCase
from unittest.mock import Mock, patch

from bridge.contracts import LabError
from construction.blender import sentinel


class Objects(dict):
    def __iter__(self):
        return iter(self.values())


def factory():
    base = Mock(library=None, users=1, is_grease_pencil=False, use_fake_user=False)
    dots = Mock(library=None, users=0, is_grease_pencil=True, use_fake_user=False)
    materials = Objects(Material=base, **{"Dots Stroke": dots})
    materials.remove = Mock()
    mesh = Mock(users=1, library=None, materials=[base])
    cube = NS(name="Cube", data=mesh, material_slots=[NS(link="DATA", material=base)])
    owners = {base: {mesh}, dots: set()}
    data = NS(is_saved=False, filepath="", libraries=[], materials=materials,
              objects=Objects(Cube=cube), meshes={"Cube": mesh}, user_map=lambda: owners)
    return NS(data=data, app=NS(background=True, build_hash=b"6dba84d904e6"))


@patch.object(sentinel, "sys", NS(platform="win32"))
class FactoryAdmission(TestCase):
    def test_only_unused_stock_dots(self):
        b = factory()
        sentinel.prepare_factory(b, {})
        b.data.materials.remove.assert_called_once_with(b.data.materials["Dots Stroke"], do_unlink=False)

    def test_refuse_drift_before_removal(self):
        for case in ("saved", "path", "job", "build", "extra", "missing", "linked",
                     "ordinary", "fake", "used", "owner", "slot", "cube", "base"):
            with self.subTest(case=case):
                b = factory()
                d = b.data
                mats = d.materials
                dots = mats["Dots Stroke"]
                if case == "saved": d.is_saved = True
                if case == "path": d.filepath = "existing.blend"
                if case == "build": b.app.build_hash = b"other"
                if case == "extra": mats["Other"] = Mock()
                if case == "missing": del mats["Dots Stroke"]
                if case == "linked": dots.library = "other"
                if case == "ordinary": dots.is_grease_pencil = False
                if case == "fake": dots.use_fake_user = True
                if case == "used": dots.users = 1
                if case == "owner": d.user_map()[dots].add(Mock())
                if case == "slot": d.objects["Cube"].material_slots[0].material = dots
                if case == "cube": d.meshes["Cube"].users = 0
                if case == "base": mats["Material"].use_fake_user = True
                with self.assertRaises(LabError):
                    sentinel.prepare_factory(b, {"input": True} if case == "job" else {})
                mats.remove.assert_not_called()
