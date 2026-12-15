"""Explicit visual fixture settings before first save, never on an existing source."""
import sys

from bridge.contracts import LabError


def configure(obj, mat, modifier):
    obj.hide_render = obj.hide_viewport = False
    obj.visible_camera = obj.visible_shadow = True
    obj.visible_diffuse = obj.visible_glossy = True
    obj.visible_transmission = obj.visible_volume_scatter = True
    mat.diffuse_color = (0.8, 0.8, 0.8, 1.0)
    mat.metallic = 0.0
    mat.roughness = 0.4
    mat.specular_intensity = 0.5
    mat.specular_color = (1.0, 1.0, 1.0)
    mat.use_backface_culling = False
    # Only the approved Windows 5.3.1 fixture has the factory Principled graph.
    if sys.platform == "win32":
        if not mat.use_nodes or mat.node_tree is None:
            raise LabError("Missing Windows sentinel shader")
        shader = mat.node_tree.nodes.get("Principled BSDF")
        if shader is None or shader.bl_idname != "ShaderNodeBsdfPrincipled":
            raise LabError("Unexpected Windows sentinel shader")
        shader.inputs["Base Color"].default_value = mat.diffuse_color
        shader.inputs["Roughness"].default_value = 0.5
        shader.inputs["Metallic"].default_value = 0.0
        shader.inputs["Alpha"].default_value = 1.0
    elif sys.platform.startswith("linux"):
        if mat.use_nodes or mat.node_tree is not None:
            raise LabError("Unexpected Cloud sentinel shader")
    else:
        raise LabError("Unreviewed visual fixture platform")
    if modifier is not None:
        modifier.show_viewport = False
        modifier.show_render = True
        modifier.levels = 1
        modifier.render_levels = 2
        modifier.subdivision_type = "CATMULL_CLARK"
        modifier.quality = 3
        modifier.boundary_smooth = "ALL"
        modifier.uv_smooth = "PRESERVE_BOUNDARIES"
        modifier.use_creases = modifier.use_limit_surface = True
        modifier.use_custom_normals = False
        if sys.platform == "win32":
            modifier.use_adaptive_subdivision = False


def save_construction(root, *, creating):
    """Full-project persistence for the proposed Windows primitive pair only."""
    if sys.platform != "win32":
        from mutation.blender.common import save
        return save(root)

    import bpy
    from lab.contracts import workspace_file
    from bridge.contracts import bounded_hash

    target = workspace_file(root, "candidate.blend")
    mats = {m.name: m for m in bpy.data.materials}
    if set(mats) != {"Material", "Sentinel_Material"} or mats["Sentinel_Material"].use_fake_user:
        raise LabError("Unexpected primitive material inventory")
    if creating:
        mats["Material"].use_fake_user = True
    if not mats["Material"].use_fake_user:
        raise LabError("Missing primitive retention flag")
    bpy.context.preferences.filepaths.save_version = 0
    status = bpy.ops.wm.save_as_mainfile(filepath=str(target), check_existing=True)
    if status != {"FINISHED"} or not target.is_file() or not target.stat().st_size:
        raise LabError("Primitive project save failed")
    bounded_hash(target, 16*1024*1024)
