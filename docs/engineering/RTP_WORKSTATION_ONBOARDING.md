# Windows workstation onboarding — local execution only

No CEO workstation was accessible in ENG-003 Cloud execution. These instructions
are a bounded handoff, not evidence that the workstation has been inventoried.
Use authorized Codex Local or a separately authorized existing desktop session;
never install remote services or infer PC access from the Cloud desktop.

## Discover without opening projects

In local PowerShell, record only relevant version/location metadata:

```powershell
Get-Command blender,python,py,git -ErrorAction SilentlyContinue | Select-Object Name,Source
py -0p
Get-ChildItem -LiteralPath "$env:ProgramFiles\Blender Foundation" -Directory -ErrorAction SilentlyContinue
Get-ChildItem -LiteralPath "$env:APPDATA\Blender Foundation\Blender" -Directory -ErrorAction SilentlyContinue
```

Also inspect Blender-specific uninstall application records and known Steam
installation/library locations, if present. Read only installation-path fields;
do not export full registry records, Steam account data or arbitrary directories.
Do not scan all drives. Check sandbox access before each additional scoped root.
No permission bypass, installation update, preference/startup overwrite or paid
add-on activation is authorized. Keep detailed paths in private local reports.

Choose an approved development directory with sufficient space; do not assume a
drive letter. Create a new, non-overwriting `RTP_RBA_LAB` only after its location is
within granted scope. Suggested empty children: repository, blender_environment,
approved_addons, craftsmanship_library, operational_projects, protected_originals,
working_copies, synthetic_fixtures, engineering_artifacts, logs, reports. Their
existence does not authorize copying production data into them.

Clone/use this repository in the lab with existing Git access. Build the package
offline using reviewed Python/setuptools as documented. Do not broaden network
access or add credentials merely because local tools are missing.

## Inventory Blender safely

Record exact executable/version, `Get-FileHash -Algorithm SHA256`, build hash,
embedded Python, installation method and approved artifact/source checksum when
available. A hash observed on an installation is not proof of official provenance.
Prepare the separate Windows manifest template; never replace the Cloud pin.

For an already authorized Blender session, the reviewed
`bridge/blender/environment_inventory.py` exposes a read-only `collect()` function.
From Blender's Python Console, use `runpy.run_path` with `run_name='rtp_inventory'`
to load that **reviewed file**, then call `collect()`. Write JSON to a new file
using mode `x` in the private lab reports directory. It reads versions, enabled
module metadata, relevant script/config paths, named RTP asset libraries and fixed
built-in RNA metadata; it does not register add-ons or export preferences. Do not
open any project to run this inventory. Do not commit its raw local paths.

For installed-but-disabled add-ons/extensions, explicitly approve each relevant
scripts/addons or extension-repository root and run the static metadata reader:

```powershell
.\.venv-test\Scripts\python.exe scripts\inventory_local_addons.py --root 'APPROVED_ADDON_ROOT' --output 'PRIVATE_LAB_REPORTS\addons_private_inventory.json'
```

Replace both placeholders with verified absolute paths. Select individual
extension repository roots rather than scanning all AppData. The reader is
bounded to immediate module metadata candidates, rejects linked paths and never
imports code. Confirm vendor licenses/dependencies manually where metadata is
insufficient. New add-on execution/installation outside the authorized synthetic
lab still needs separate approval.

## Candidate craftsmanship files

After identifying an explicitly relevant RTP project root, enumerate only `.blend`
file names, sizes and modification timestamps at bounded depth. Exclude links and
stop if the result is too broad. Do not read/hash file contents, open, copy, pack,
export or upload production projects under this discovery authorization.
Record Yabitsu, Nanamagari and Hakone candidates privately with proposed benchmark
categories. CEO must approve exact selected files/copies and source/asset rights
before detailed inspection or transfer. A future approved benchmark package needs
original/copy hashes, scoped objects, permitted assets, expected outputs and
private storage; its creation is not authorized merely by these instructions.

## Windows qualification gate

The current runner deliberately accepts only the reviewed Cloud candidate. The
Windows template is non-executable and incomplete. After local identity/provenance
review, an engineering PR must add a separate platform profile and its tests,
including embedded-Python differences, without altering the accepted Cloud pin.
Only then run the existing ENG-002 positive/negative fixture checker and ENG-003
fixture preparation/checker on Windows in new isolated workspaces. Confirm real
processes, stored geometry and unchanged source/copy hashes; Windows Python CI is
not this qualification. No production files are test inputs.
