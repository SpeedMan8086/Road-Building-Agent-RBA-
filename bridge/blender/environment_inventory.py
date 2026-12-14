"""Read-only Blender/RNA inventory. Never imports/enables third-party add-ons."""

import json
from pathlib import Path
import platform
import sys
import bpy

OPERATORS = ("mesh.extrude_region_move", "mesh.extrude_edges_move", "transform.translate", "transform.rotate",
             "transform.resize", "transform.vert_slide", "mesh.duplicate_move", "mesh.separate",
             "object.shade_smooth", "object.modifier_add", "uv.follow_active_quads", "uv.cube_project",
             "uv.align", "mesh.remove_doubles", "object.convert")


def collect():
    operators = {}
    for identifier in OPERATORS:
        group, name = identifier.split(".")
        try:
            operator = getattr(getattr(bpy.ops, group), name)
            rna = operator.get_rna_type()
            properties = []
            for prop in rna.properties:
                if prop.identifier == "rna_type":
                    continue
                item = {"id":prop.identifier,"type":prop.type,"description":prop.description}
                default = getattr(prop,"default",None)
                item["default"] = default if type(default) in (str,int,float,bool,type(None)) else "unavailable"
                if prop.type == "ENUM":
                    item["enum_items"] = [e.identifier for e in prop.enum_items]
                properties.append(item)
            operators[identifier] = {"available":True,"properties":properties,"execution_tested":False,
                                     "context_status":"RNA inventory only; synthetic compatibility test required"}
        except (AttributeError, RuntimeError) as exc:
            operators[identifier] = {"available":False,"error":str(exc)}
    addons=[]
    for addon in bpy.context.preferences.addons:
        module = sys.modules.get(addon.module)
        info = vars(module).get("bl_info",{}) if module else {}
        addons.append({"module":addon.module,"enabled":True,
                       "metadata":{k:info.get(k) for k in ("name","version","author","blender")},
                       "source_license_dependencies":"not established; no source or preferences exported"})
    return {"schema_version":1,"blender_version":bpy.app.version_string,
            "build_hash":bpy.app.build_hash.decode(errors="replace"),"embedded_python":platform.python_version(),
            "enabled_modules":addons,"script_paths_local_only":bpy.utils.script_paths(),
            "user_config_local_only":bpy.utils.user_resource("CONFIG"),
            "rtp_asset_libraries_local_only":[{"name":lib.name,"path":lib.path} for lib in bpy.context.preferences.filepaths.asset_libraries
                if any(key in lib.name.lower() for key in ("rtp","hakone","yabitsu"))],
            "operators":operators,"installed_disabled_modules":"requires separately scoped static metadata inventory",
            "production_preferences_modified":False}


if __name__ == "__main__":
    root = Path(sys.argv[sys.argv.index("--")+1])
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
    from lab.contracts import workspace_file, write_json
    write_json(workspace_file(root,"environment_inventory.json"),collect())
