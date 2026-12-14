"""Fixed headless version probe; prints no environment variables or credentials."""

import json
import platform
import sys

import bpy

print("RBA_LAB_PROBE=" + json.dumps({
    "blender_version": bpy.app.version_string,
    "build_hash": bpy.app.build_hash.decode("utf-8", errors="replace"),
    "build_date": bpy.app.build_date.decode("utf-8", errors="replace"),
    "build_time": bpy.app.build_time.decode("utf-8", errors="replace"),
    "embedded_python": platform.python_version(),
    "python_executable": sys.executable,
    "platform": platform.system(),
    "architecture": platform.machine(),
    "autoexec_enabled": bpy.context.preferences.filepaths.use_scripts_auto_execute,
}, sort_keys=True))
