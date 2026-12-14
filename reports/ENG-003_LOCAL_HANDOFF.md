# ENG-003 local execution handoff

## Completed in Cloud

Read-only typed synthetic inspection bridge, exact hash allowlists, bounded
process/results, source/copy integrity checks, actual two-fixture Blender
qualification and worker-side denial, independent scene expectations, expanded
tests, RNA inventory, two narrow built-in UV experiments, tool registry proposal
and sanitized environment inventory. See the completion report for exact commits,
commands, evidence and CI. Nothing demonstrates access to the CEO's PC.

## Prerequisites and minimum access

Authorized Codex Local/existing Windows desktop; read permission for verified
Blender installation and explicitly relevant script/config directories; write
permission for one approved new lab directory; existing repository connection;
reviewed Python 3.12/setuptools 84.2.1. No credentials, remote service or elevated
global access is needed by design. Request only missing scoped filesystem or
application permission through the supported mechanism, never bypass controls.

## Local sequence and expected results

1. Run the scoped discovery in `RTP_WORKSTATION_ONBOARDING.md`. Expected: actual
   installation paths/versions or explicit absence, not assumed drive letters.
2. Create the approved empty lab structure without moving existing files. Keep
   raw local reports under its reports directory, never public Git.
3. Inspect the chosen executable's identity/version/provenance. Export read-only
   in-session inventory from the reviewed `collect()` function and static metadata
   from explicitly authorized addon roots. Expected files:
   `reports/blender_private_inventory.json`, `reports/addons_private_inventory.json`.
   Review/redact paths before producing a sanitized GitHub summary.
4. Fill `WINDOWS_LAB_MANIFEST.template.json` privately. Expected: exact executable
   and distribution identity, embedded Python, origin, unknown fields labelled,
   approval state still pending until reviewed. Do not loosen Cloud hashes.
5. Submit a small engineering change for reviewed separate Windows platform
   support. The current Cloud-only binary gate intentionally blocks Windows;
   successful Python tests do not waive it.
6. After that review, install package 0.1.0 in the isolated venv and run:

```powershell
.\.venv-test\Scripts\python.exe scripts\check.py
.\.venv-test\Scripts\python.exe scripts\check_blender_lab.py --blender 'VERIFIED_WINDOWS_BLENDER_EXE' --output-parent 'PRIVATE_ARTIFACT_ROOT'
.\.venv-test\Scripts\python.exe scripts\prepare_bridge_fixtures.py --blender 'VERIFIED_WINDOWS_BLENDER_EXE' --output-parent 'PRIVATE_ARTIFACT_ROOT'
.\.venv-test\Scripts\python.exe scripts\check_bridge.py --host-config 'PRINTED_HOST_CONFIG_PATH'
```

   Expected: actual independent Blender processes, Road Test 001 counts/coordinates,
   seven-object scene expectations, unchanged originals/copies, explicit exit-17
   negative cases, bounded logs and `qualification.json`. Keep generated .blend,
   images, host configs and private inventories locally. No silent skip counts.
7. Identify candidate RTP filenames/sizes/timestamps only within approved project
   roots. Do not open/copy/hash full protected files. Propose exact benchmark copies
   and obtain separate CEO authorization, asset rights and transfer permission.
8. Review exact Edge Tools/LoopTools/UniV modules, license/redistribution limits,
   parameters/context and dependencies. Only approved synthetic compatibility tests
   may execute reviewed third-party operators; no automatic enabling or installation.

## Decisions and blockers

- Actual Windows endpoint is not attached to this Cloud chat; workstation inventory
  and Windows Blender testing remain outstanding.
- CEO/local engineer must select the lab location and actual Blender candidate.
- Windows binary provenance/profile review and embedded-Python compatibility are
  required; no known version or path is invented.
- Exact add-on identities, licensing and operator compatibility remain unknown.
- CEO must select exact production benchmark copies and permitted assets; discovery
  is not project inspection/copy/Cloud-transfer authorization.
- ENG-004 must address stronger containment, scoped approvals, checkpoint/rollback
  and recovery before any active agent mutation or real-project inspection.

Cloud artifacts are local to the Cloud environment. Only explicitly approved
synthetic artifacts/source may be transferred; GitHub is not general asset storage.
