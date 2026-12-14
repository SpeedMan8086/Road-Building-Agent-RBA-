# ENG-002 Blender Engineering Laboratory

Engineering-only synthetic validation, not an operational RBA or production
bridge. `engineering/ENG-002.md` supersedes the old scheduling pointer without
changing any of the 13 pinned documents. `rba.tools` remains unchanged/read-only.

## Versions and provenance

`lab/manifest.json` records a Cloud lab candidate: Blender 4.3.2, preinstalled
Debian package `blender 4.3.2+dfsg-2`, amd64, executable `/usr/bin/blender` with
its pinned SHA-256, and embedded Python 3.13.5. Harness Python is 3.12.14.
Blender reports build hash/date/time as `Unknown`. The original installation
transaction and package archive checksum are unavailable. This is **not** an
attested official Blender download. The executable pin does not attest shared
libraries or the OS. No download, add-on, third-party asset or network change is
needed. A new distribution requires an approved official source and verified
artifact checksum recorded in the manifest; never replace a pin just to bypass
an integrity error. Production version selection remains pending.

Package 0.0.2 still has no runtime dependencies. The lab stays outside the installed
RBA wheel/dispatcher; it is repository engineering tooling. Fixed Blender scripts
use embedded Python, independently of the harness venv and its site packages.

## Cloud setup and execution

From the repository root, using provisioned Python 3.12.14/setuptools 84.2.1:

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
python -m venv .venv-test
.venv-test/bin/python -m pip install --no-index --no-deps --find-links dist rtp-rba==0.0.2
.venv-test/bin/python scripts/check.py
.venv-test/bin/python scripts/run_blender_lab.py --blender /usr/bin/blender
.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender
```

Use a fresh venv or reinstall 0.0.2 into the engineering venv. The single run
prints its unique workspace. The integration checker runs one nominal road and
one intentionally corrupted synthetic road, retaining both. Missing, unpinned or
incompatible Blender fails rather than silently skipping. For the negative alone:

```sh
.venv-test/bin/python scripts/run_blender_lab.py --blender /usr/bin/blender --negative-test
```

Expected: CLI exit 1, verification subprocess exit 17, failed `coordinates` check.
A failure for another reason is not a successful negative qualification. Timeout
and crash unit tests use controlled doubles, not Blender integration evidence.
`--timeout` bounds each process (default 60 seconds, maximum 300).
`--output-parent` accepts an existing absolute unlinked engineering directory;
`mkdtemp` creates a unique child. Default: system temporary directory. For retained
local evidence use ignored `artifacts/eng002/`. No existing .blend input or arbitrary
script argument is accepted. Fixed output names reject existing files, traversal,
alternate streams, symlinks and junctions. All lab writes target the new workspace.

## Windows

Python-only hosted CI retains the ENG-001 Windows 3.12.10 compatibility pin. Its
Blender inventory checks PATH and the usual Program Files installation directory;
`integration_status: NOT RUN` is not an integration pass. No Windows Blender
candidate is reviewed/pinned yet; the runner denies that platform explicitly.
After approval of a Windows candidate with verified artifact provenance/checksum,
executable hash and Blender/embedded-Python versions, use:

```powershell
py -3.12 -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
py -3.12 -m venv .venv-test
.\.venv-test\Scripts\python.exe -m pip install --no-index --no-deps --find-links dist rtp-rba==0.0.2
.\.venv-test\Scripts\python.exe scripts/check.py
.\.venv-test\Scripts\python.exe scripts/check_blender_lab.py --blender 'C:\approved-lab\Blender\blender.exe'
```

That binary path is a placeholder, not a verified installation. The final command
must deny execution until a Windows candidate is reviewed. An official Windows
distribution may embed a different Python version from Debian: review/model that
platform difference explicitly. The CEO's workstation and production version are
not qualified by hosted CI or Cloud tests. No automatic download is configured.

## Fixture, process isolation and verification

`lab/fixtures/road001.json` contains the exact eleven stations, 22 explicit expected
vertices, ten wound quads, expected counts and 1e-5 m tolerance. SHA-256 pins its
bytes; `.gitattributes` preserves LF on Windows. Span is along Y, not perpendicular
real-road width. The tolerance applies only to this synthetic numerical test.

The creator computes vertices from stations, removes defaults, sets meters and
saves one identity-transformed mesh. A separate verifier never imports creator
code or reads its log: a fresh Blender process opens the generated .blend with
scripts disabled and reads actual mesh data. It compares coordinates/indices,
edge incidence, connectivity, loose geometry, counts, face/triangle areas and
upward normals, identity transforms and units. Hash/path and different process
IDs bind evidence to the actual saved artifact; creation alone is not a pass.

Commands are recorded in full and have the fixed shape:

```text
<pinned blender> --background --factory-startup --disable-autoexec --threads 1
  --python-exit-code 17 --python <fixed engineering script> -- <validated arguments>
```

The harness uses argument arrays, no shell, bounded timeouts, a controlled working
directory and allowlisted environment. HOME, user scripts/preferences, temp and
caches are redirected into the workspace. API secrets, PYTHONPATH, proxy
credentials and inherited BLENDER overrides are not forwarded to Blender.

## Evidence and boundaries

Workspaces retain `.blend`, fixture, structured create/verify/run JSON, version
probe, exact commands/exit codes, stdout/stderr, source/artifact hashes and sizes.
`qualification.json` links positive and negative workspaces. `.blend` hashes can
differ between runs due to serialization/runtime data: geometry is deterministic,
not necessarily the archive bytes.

Top and perspective SVG/PNG wireframes project **actual reopened mesh vertices
and edges**. These are data visualizations, not screenshots, shaded renders or
simulator evidence. No image libraries or external assets are used. Keep binaries
and images out of Git; retain them in authorized storage before Cloud expires.

This is trusted engineering code, not an OS sandbox or authentication boundary.
Preflight checks have check/use races; digest verification cannot prevent later
binary replacement or contain a compromised Blender. Direct engineering scripts
are not model tools. Timeout kills the direct subprocess; descendant containment,
memory/output limits, hostile-file isolation, Windows reparse hardening and secure
artifact handoff remain unqualified. Result checks are not a security proof.

ENG-003 should qualify bounded read-only inspection on authorized copies and
protected bridge isolation, typed contracts and evidence handling. Writes to real
projects still require scoped authorization, checkpoints, rollback/recovery and
policy safeguards. No Hakone construction, deployment or self-merge is enabled.
