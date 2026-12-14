# ENG-007 • Visual road, physics road and directional UVs

Cloud synthetic qualification submitted for review. Package 0.2.2, branch
codex/eng-007-visual-physics-uv from main a704417. Independent [oracle](../products/ORACLE.md)
commit `3d11be0635c032fcc2fe15d710341d8a9077f952` preceded implementation. Tested implementation
`959d9cb582fa8eda479f5912ebad48f51d0c5579`. Report updates contain evidence only.

## Decision

Use Simple level 2 on these planar and matched grade-break fixtures only. It
preserved the joined/chunk connection within 0.000001 m and used one quarter
of level 3's quads. **No tested subdivided profile qualifies the banked bend.**
Level zero supplies a translated control. The geometry of the nonplanar visual
quads depends on their diagonal. Even with original anchors preserved, Simple
changed the triangulated surface by up to 10.477 mm. Catmull-Clark level 3
reached 50.156 mm on matched bend samples and left samples uncovered. At
the grade break its joined row departed from the separate edges by 186.339 mm.
The separate edges still agree with each other. An eligible comparison remains
awaiting review. All exports stay disabled.

## Actual persisted evidence

[Wireframes and UV checker projection](ENG-007_PROJECTION.svg) use reopened
arrays. [Signed section profiles](ENG-007_PROFILES.svg) compare all subdivided bend products. [Structured measurements](ENG-007_QUALIFICATION.json) include per-loop UVs
on the control, all profile errors, signed extrema, section series, complete
artifact SHA-256 and sizes for candidates, checkpoints, recovery, snapshots and
process records, approvals, PIDs and exit codes. Section rows give face parameter,
signed width difference in metres, bank difference in radians and elevation
difference in metres. PROFILE logs give zero-based specimen index, seconds in the
apply stage and process peak RSS in KiB so far. FOLLOW logs give specimen index
and maximum loop difference from the mathematical mapping. The original labs
remain private under `artifacts/eng007/eng007-mtij63an`. Regenerate with the commands below.
Cloud storage is temporary. The report excludes secret keys and binary projects.

Visual 001 is the 6 m by 4 m seed extended to two faces. 002 is its translated,
rotated and rescaled counterpart. Object transforms remain identity. Both
Follow Active Quads outputs matched all eight expected loops exactly. BMesh
edit selection used face zero and all UV loops with LENGTH_AVERAGE. On survey B
the continuous trial diverged by 7.18634 UV units from the region-specific
mapping with two intentional resets. This comparison includes the resets and
cannot isolate curvature alone. Road 003 uses 8 RoadWhiteLines, 8 RoadNoLines
and 9 RoadWhiteLinesCracked faces. All reopened UV loops met 1e-5. Fixed U span
allows intentional stretching. Plain uses horizontal width over two. All physics
objects have independent meshes, PHYSICS ROAD only and no UV layer. Placeholder
materials have no external textures. The SVG is a data projection, no texture
render was run. Original material IDs and user counts, shared guard materials,
modifiers, UVs and transforms were checked. Actual Blender 4.3.2 ran separately
for creation, mutation, inspection and recovery.

## Measured subdivision matrix

Counts are actual vertices / edges / quads / triangles. Error is maximum absolute
signed vertical residual on matched samples relative to the visual triangles
lowered by 1 mm. Passing requires full sampled coverage and all precommitted
geometry limits. 004 is joined, 005 and 006 are separate chunks. Their common
visual edge is identical with an intentional material and UV change.

| Profile | Road | Counts | Max mm | Missing | Surface |
|---|---|---|---:|---:|---|
| cat2 | 001 | 45 / 76 / 32 / 64 | 0.000000 | 0 | pass |
| cat2 | 002 | 45 / 76 / 32 / 64 | 0.000311 | 0 | pass |
| cat2 | 003 | 505 / 904 / 400 / 800 | 50.126157 | 99 | fail |
| cat2 | 004 | 45 / 76 / 32 / 64 | 67.274314 | 0 | fail |
| cat2 | 005 | 25 / 40 / 16 / 32 | 0.000000 | 0 | fail |
| cat2 | 006 | 25 / 40 / 16 / 32 | 0.000082 | 0 | fail |
| cat3 | 001 | 153 / 280 / 128 / 256 | 0.000000 | 0 | pass |
| cat3 | 002 | 153 / 280 / 128 / 256 | 0.000311 | 0 | pass |
| cat3 | 003 | 1809 / 3408 / 1600 / 3200 | 50.156434 | 199 | fail |
| cat3 | 004 | 153 / 280 / 128 / 256 | 74.164507 | 0 | fail |
| cat3 | 005 | 81 / 144 / 64 / 128 | 0.000000 | 0 | fail |
| cat3 | 006 | 81 / 144 / 64 / 128 | 0.000082 | 0 | fail |
| control | 001 | 6 / 7 / 2 / 4 | 0.000000 | 0 | pass |
| control | 002 | 6 / 7 / 2 / 4 | 0.000047 | 0 | pass |
| control | 003 | 52 / 76 / 25 / 50 | 0.000013 | 0 | pass |
| control | 004 | 6 / 7 / 2 / 4 | 0.000013 | 0 | pass |
| control | 005 | 4 / 4 / 1 / 2 | 0.000000 | 0 | pass |
| control | 006 | 4 / 4 / 1 / 2 | 0.000013 | 0 | pass |
| simple2 | 001 | 45 / 76 / 32 / 64 | 0.000000 | 0 | pass |
| simple2 | 002 | 45 / 76 / 32 / 64 | 0.000192 | 0 | pass |
| simple2 | 003 | 505 / 904 / 400 / 800 | 10.477045 | 0 | fail |
| simple2 | 004 | 45 / 76 / 32 / 64 | 0.000082 | 0 | pass |
| simple2 | 005 | 25 / 40 / 16 / 32 | 0.000000 | 0 | pass |
| simple2 | 006 | 25 / 40 / 16 / 32 | 0.000082 | 0 | pass |
| simple3 | 001 | 153 / 280 / 128 / 256 | 0.000000 | 0 | pass |
| simple3 | 002 | 153 / 280 / 128 / 256 | 0.000311 | 0 | pass |
| simple3 | 003 | 1809 / 3408 / 1600 / 3200 | 10.477045 | 0 | fail |
| simple3 | 004 | 153 / 280 / 128 / 256 | 0.000082 | 0 | pass |
| simple3 | 005 | 81 / 144 / 64 / 128 | 0.000000 | 0 | pass |
| simple3 | 006 | 81 / 144 / 64 / 128 | 0.000082 | 0 | pass |

The [method](../docs/engineering/ROAD_PRODUCTS.md) describes exact settings,
limits and reference conventions. All stored physical vertices and triangle
centroids were sampled, with visual centroids checked in reverse. Near-edge
matches within 1e-5 m are separately counted. This measures finite samples.
Numerical tolerance does not establish drivability. Export splitting at UV,
material and normal discontinuities may increase vertices. The 60k precaution
has no verified exporter interpretation.

## Authority, failures and recovery

The signed store binds schema 4 to the exact file and semantic revision, fixed
scope, recipe, issuer, expiration, nonce and one-use budget. The geometry-only
dependency remained current after a one-repeat UV shift. Raising visual 001's
last pair by 0.125 m left the previous physics intact and marked stale in the
signed validation record. A fresh authorization on the exact stale revision
rebuilt only that derivative. Prior artifacts remain available. The persisted
ledger records the derivation geometry hash, so currency is recomputed on open.
No standalone accepted state exists.

The engineering fault moved a protected sentinel vertex 0.25 m. Blender rejected
the candidate with exit 17. The old source, checkpoint and recovered file share
SHA-256 `b85bb399b92a4b4a038dedb177cf62fdc38b2c74bc9af128fbca7b0cd3a283a3`. The quarantined candidate has SHA-256
`7d964e483132828abf5b46064381dc6b4cb9725ad45c4c2a1af3ab11203848d1`. A fresh process verified recovered
semantics. Replay was denied. Additional negative cases modify copies of
reopened arrays on the host. They cover UV mirror, wrong material, shared user
count, mismatched seam, wrong offset, alias, stale source, transform, topology
and provisional evidence. Unit tests exercise growth bounds and unauthorized
requests. These injections are distinguished from actual Blender corruption.

Two early native SIGBUS failures during curved UV preparation triggered verified
recovery. Memory observations did not establish the cause. The third run used
mathematical bend mapping and completed geometry. The final implementation
uses BMesh selection to run the curved operator trial successfully. A separate
measurement failure counted edge roundoff on the translated rectangle as
missing using dimensionless barycentric bounds. The verifier now checks actual
edge distance against the original metric XY tolerance. No threshold was raised. A test-runner import collision interrupted the first combined host fault suite. A distinct deepcopy import fixed it.

## Reproduction and limits

Cloud Linux x86-64, Python 3.12.14, Blender 4.3.2 embedded Python 3.13.5.
Preinstalled Debian 4.3.2+dfsg-2 executable /usr/bin/blender SHA-256
0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4.
Build hash/date and original archive provenance unavailable. No new dependencies.
From the checkout use .venv-test/bin/python for scripts and the existing build
backend for the wheel. P denotes an absolute existing artifacts/eng007 directory.
Use the fresh config path printed by preparation.

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/eng007/wheels .
.venv-test/bin/python -m pip install --no-index --no-deps artifacts/eng007/wheels/rtp_rba-0.2.2-py3-none-any.whl
P="$PWD/artifacts/eng007"
.venv-test/bin/python scripts/check.py
.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender --output-parent "$P"
.venv-test/bin/python scripts/prepare_bridge_fixtures.py --blender /usr/bin/blender --output-parent "$P"
.venv-test/bin/python scripts/check_bridge.py --host-config "$P/eng003-ta_e6qff/host_config.json"
.venv-test/bin/python scripts/check_mutation.py --output-parent "$P"
.venv-test/bin/python scripts/check_construction.py --output-parent "$P"
.venv-test/bin/python scripts/check_boundary.py --output-parent "$P"
.venv-test/bin/python scripts/check_products.py --output-parent "$P"
```

Local tests passed 127 of 127 including all prior 114. ENG-002 through ENG-006
actual Blender suites passed. ENG-007 completed five matrix plans, three revision
transactions and one actual rejection with recovery. 
[PR #9](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/9)
passed [run 49303923355](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49303923355)
at eb611214918710deeac3d34b08292654991aa430. Ubuntu Python 3.12.14 passed 127.
Windows Python 3.12.10 passed 123 and skipped four platform-specific checks
for Linux seccomp, parent death, worker file modes and POSIX key permissions.
Both jobs passed the installed doctrine entry point. The PR links the subsequent
report-only run.

All thirteen doctrine pins and production dispatcher remain intact. Fixed workers
retain seccomp, private modes, parent-death handling and resource caps. Same-user
key access, filesystem races, whole-journal rollback, descendant supervision,
disk quota and sudden power loss remain open. No hostile-file safety claim.
Windows Blender, local inventory, founder add-ons, exporter and simulator were
NOT RUN. The QR-linked Windows PC was unavailable to this Cloud session. See
[local checklist](ENG-007_LOCAL_HANDOFF.md). No production project was accessed.
Generalized inputs, real collision, rendering quality and production material
settings remain unqualified. Before using banked derivatives investigate
triangle-preserving refinement. ENG-008 can separately explore permission-aware
synthetic coordinate registration and evidence provenance.

## Changed files

- `docs/engineering/ROAD_PRODUCTS.md`
- `docs/engineering/RTP_TOOL_REGISTRY.json`
- `docs/engineering/RTP_TOOL_REGISTRY.md`
- `mutation/blender/snapshot.py`
- `mutation/containment.py`
- `mutation/host.py`
- `mutation/script_pins.json`
- `products/ORACLE.md`
- `products/blender/corrupt.py`
- `products/blender/inspect.py`
- `products/blender/mutate.py`
- `products/blender/operations.py`
- `products/blender/snapshot.py`
- `products/blender/source.py`
- `products/contracts.py`
- `products/host.py`
- `products/plans.py`
- `products/script_pins.json`
- `products/store.py`
- `products/surface.py`
- `products/validation.py`
- `pyproject.toml`
- `reports/ENG-007_COMPLETION_REPORT.md`
- `reports/ENG-007_LOCAL_HANDOFF.md`
- `reports/ENG-007_PROFILES.svg`
- `reports/ENG-007_PROJECTION.svg`
- `reports/ENG-007_QUALIFICATION.json`
- `scripts/check_products.py`
- `src/rba/__init__.py`
- `tests/test_products.py`
