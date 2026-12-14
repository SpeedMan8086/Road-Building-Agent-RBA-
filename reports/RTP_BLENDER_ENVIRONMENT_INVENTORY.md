# RTP Blender environment inventory — sanitized

**Observed environment: Codex Cloud, not the CEO's Windows workstation.** No local
Windows execution endpoint or workstation mount is available. The offered desktop
belongs to this Linux Cloud machine. No remote-access mechanism was installed.

Machine-readable summary: `RTP_BLENDER_ENVIRONMENT_INVENTORY.json`.

| Item | Observed |
| --- | --- |
| OS | Debian 13.7 / Linux 6.18.64 x86_64 |
| CPU | 3 processors visible to affinity; cgroup quota equivalent to 2 cores |
| Memory | ~9.7 GiB visible; cgroup limit 8 GiB |
| Storage | ~7.4 GiB available on shared workspace/tmp overlay at inspection |
| GPU | No exposed `/dev/dri` or `nvidia-smi`; underlying host GPU unknown |
| Filesystem | Sandbox reads; writes in `/workspace` and `/tmp`; no Windows drives |
| Python | Harness 3.12.14; system/Blender embedded 3.13.5 |
| Blender | Preinstalled Debian 4.3.2+dfsg-2 amd64 |
| Build identity | Blender build hash/date/time Unknown; executable pin matches ENG-002 |
| Development tools | Git, GCC, Python/pip; CMake not found on PATH |

Factory-startup enabled modules: `io_anim_bvh`, `io_curve_svg`,
`io_mesh_uv_layout`, `io_scene_fbx`, `io_scene_gltf2`, `cycles`, `pose_library`,
`bl_pkg`. These are Cloud factory settings, not CEO preferences. A static,
non-importing scan of the Debian `addons_core` directory found 14 metadata
candidates; none were installed, enabled or executed by the scanner. This does
not establish rights or compatibility of any CEO-installed add-on.

Actual RNA inventory confirmed 15 built-in operator IDs; sanitized details are
in `docs/engineering/BLENDER_BUILTIN_RNA.json`. The raw inventory with script/config
paths remains in ignored local artifacts. No complete preferences database,
activation key, browser data, personal files or unrelated configuration was read.

Outstanding on the CEO workstation: installation versions/builds/provenance,
enabled and disabled add-ons, extensions, exact Edge Tools/LoopTools/UniV modules,
authors/versions/licenses/dependencies, presets, startup configuration, relevant
asset library paths, candidate project metadata and actual Windows Blender tests.
All are **unknown/pending**, not absent and not qualified. Follow the local handoff;
no production project may be opened or copied without exact-file approval.
