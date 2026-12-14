"""Windows hosted runner availability inventory, NOT an integration pass."""

import json
import os
from pathlib import Path
import shutil

paths = []
if binary := shutil.which("blender"):
    paths.append(binary)
program_files = os.environ.get("ProgramFiles")
if program_files:
    paths.extend(str(p) for p in (Path(program_files) / "Blender Foundation").glob("Blender*/blender.exe"))
print(json.dumps({"check": "Windows Blender availability inventory", "candidates": sorted(set(paths)),
                  "integration_status": "NOT RUN",
                  "reason": "No reviewed Windows Blender binary is pinned in lab/manifest.json; no automatic downloads"}, indent=2))
