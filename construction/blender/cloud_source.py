"""Linux 4.3.2 fixed-source persistence only. No diagnostic filtering."""
import sys
from bridge.contracts import LabError, bounded_hash
from lab.contracts import workspace_file

# Keep factory IDs alive without altering their stored flags or assigning
# materials to protected geometry. Check this additional scene state separately.
PREFIX = "RBA_fixture_keep_"
STOCK = {"Material", "Dots Stroke"}


def retention(bpy, *, creating):
    if (sys.platform != "linux" or bpy.app.version != (4, 3, 2)
            or len(bpy.data.scenes) != 1):
        raise LabError("Unreviewed Cloud fixture")
    scene = bpy.context.scene
    mats = {m.name: m for m in bpy.data.materials}
    if not {"Material", "Sentinel_Material"} <= mats.keys() <= STOCK | {"Sentinel_Material"}:
        raise LabError("Unexpected Cloud source materials")
    expected = {PREFIX + name: mats[name] for name in STOCK if name in mats}
    existing = {key for key in scene.keys() if key.startswith(PREFIX)}
    if creating:
        if existing:
            raise LabError("Retention slot collision")
        for key, mat in expected.items():
            scene[key] = mat
    elif existing != expected.keys():
        raise LabError("Unexpected retention slots")
    if any(scene.get(key) != mat for key, mat in expected.items()):
        raise LabError("Changed fixture retention")


def save_source(root):
    import bpy
    target = workspace_file(root, "candidate.blend")
    retention(bpy, creating=True)
    bpy.context.preferences.filepaths.save_version = 0
    result = bpy.ops.wm.save_as_mainfile(filepath=str(target), check_existing=True)
    if result != {"FINISHED"} or not target.is_file() or not target.stat().st_size:
        raise LabError("Cloud project save failed")
    bounded_hash(target, 16 * 1024**2)
