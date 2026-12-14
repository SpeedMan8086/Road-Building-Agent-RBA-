# ENG-003 completion report

Status: Cloud synthetic inspection qualified; submitted for Project Management review. CEO acceptance remains required. Windows Blender, workstation inventory and third-party add-on qualification remain outstanding. No production access, construction, deployment or merge performed.

## Implementation identity and preservation

Implementation: `ab56f48fcabff85fec9c6983a0d313b9d5d1e752` on `codex/eng-003-protected-blender-bridge`, based on current main `f19f73c`. Independent synthetic expected results were committed first in `5b43473`, before inspector implementation and qualification. This report is a subsequent documentation commit. Package version is 0.1.0.

All thirteen hash-pinned governing documents, North Star v1.0.0, existing doctrine integrity verification, original production dispatcher, accepted lab implementation and original 31 tests are unchanged. The new bridge is an engineering-only CLI with typed fixture-ID requests, not an unrestricted agent execution facility. No paid APIs, credentials, add-on installation, new dependency downloads, network expansion or proprietary assets were used.

## Environment and provenance

This is Codex Cloud, not the CEO's Windows workstation. Checkout: `/workspace/Road-Building-Agent-RBA-`. Debian 13.7, Linux x86_64; three visible processors with two-core cgroup quota, 8 GiB memory limit, approximately 7.4 GiB initially free shared overlay storage. No exposed GPU device was found; physical host GPU is unknown. Writable engineering roots are `/workspace` and `/tmp`; OS and sandbox restrictions remain in force. Git, GCC and Python/pip are available. No authorized Windows desktop or workstation filesystem is connected.

Harness Python: 3.12.14. Blender embedded/system Python: 3.13.5. Actual Blender: `/usr/bin/blender`, 4.3.2, Debian package `4.3.2+dfsg-2` amd64. Executable SHA256: `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`. Build hash/date/time report `Unknown`; original distribution URL and distribution archive checksum are unavailable. The accepted Cloud candidate was reverified, not silently replaced. See the sanitized [inventory](RTP_BLENDER_ENVIRONMENT_INVENTORY.md) and corresponding JSON.

## Implemented behavior

The trusted host config approves exactly two synthetic fixture IDs and hashes, fixed scripts and binary, roots and hard maximum limits. Requests cannot specify paths, scripts or writes. Input/path/link/size checks precede exclusive bounded copying into fresh workspaces. Doctrine, script identities, binary identity, source and copied-file hashes are checked. Blender runs with factory configuration, isolated environment, disabled autoexec and UI loading, explicit failure exit code and bounded execution/output. Reports distinguish observed stored data, derived topology, naming inference and unavailable information.

Inspection includes scene/collection/object inventories, local and world transforms/bounds, stored indexed mesh data, normals/areas/triangles, components and boundary chains, loose and non-manifold candidates, materials/face slots, bounded UV values, safe modifier metadata and explicit non-mesh handling. Results undergo host schema, finite-value, index, topology and independent fixture validation. No save/edit operation is exposed. Proposed construction tools are inactive registry records only.

Limits: 16 MiB input, 1 MiB combined subprocess output, 2 MiB report, 60 seconds per subprocess, 32 objects, 4096 vertices/faces and 16384 UV records. Limits can be lowered, not expanded by a request.

## Commands and actual results

Run from checkout using the existing isolated environment:

```sh
.venv-test/bin/python -m pip install --no-index --no-deps --no-build-isolation .
.venv-test/bin/python scripts/check.py
.venv-test/bin/python -m compileall -q bridge scripts tests src
.venv-test/bin/python -m pip check
git diff --check
.venv-test/bin/python scripts/prepare_bridge_fixtures.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng003
.venv-test/bin/python scripts/check_bridge.py --host-config /workspace/Road-Building-Agent-RBA-/artifacts/eng003/eng003-5nptf2ad/host_config.json
.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng003
```

Offline package installation succeeded. All **47 automated tests passed**, including all original 31, with zero local skips (last full unit run 1.911 seconds). Compile, dependency and whitespace checks passed. Sixteen new tests cover typed/unsupported/mutation requests, unknown IDs, traversal/link/nonregular/oversized/modified input, existing output preservation, malformed and contradictory records, geometry/material/UV/transform consistency, source corruption, real controlled Python subprocess timeout/descendant cleanup/output/report bounds, and non-executing static add-on metadata parsing. Controlled doubles are used for selected host failure tests and are not Blender integration evidence.

Actual committed-implementation integration created and saved both fixtures, then opened them through independent Blender inspection processes. Both passed the independent expected-result checks. Actual Blender denial with object limit lowered to one exited 17 as required and preserved the source/copy. Each inspection also independently probed executable identity. Exact commands, elapsed times and logs are in each audit/workspace.

| Fixture | Inspector PID | Exit | Result |
|---|---:|---:|---|
| Road001 | 3174 | 0 | Passed |
| RTP multi-object scene | 3202 | 0 | Passed |
| Multi-object scene, object limit 1 | 3229 | 17 | Expected bounded-worker denial passed |

Evidence root, relative to checkout: `artifacts/eng003/eng003-5nptf2ad/`. `qualification.json` records all three results. Nominal workspaces are `runs/inspection-52h2ofdc` and `runs/inspection-9lsby8nw`; denial workspace is `runs/inspection-cx6lo49m`. Each includes audit JSON, machine/human inspection results where successful, and separated stdout/stderr logs. Artifacts are ignored local engineering files, not public asset uploads.

## Geometry and preservation

Road001 independently matched **22 vertices, 31 edges, 10 quads, 20 triangles, 22 boundary edges, 9 interior edges, one connected component and zero loose vertices/edges**. Explicit accepted coordinates, face winding, upward normals, metric units and identity transforms passed. These are synthetic measurements, not real-world accuracy claims.

The seven-object scene contains six meshes and one EMPTY, totaling **31 vertices, 33 edges, 10 faces and 16 triangles**. Nested Roads, Infrastructure/Gutters/Walls, Environment and Diagnostics memberships matched the precommitted specification. Visual and physics road meshes each have 6 vertices, 7 edges, 2 quads, 4 triangles, 6 boundary edges and one interior edge. Visual-road translation (10,20,1), rotation Z pi/2 and scale (2,1,1) yielded world bounds (9,20,1) to (11,28,1). Two material slots and face indices 0/1, the exact eight RoadUV values and disabled-viewport SUBSURF metadata matched. Gutter/wall each have one quad; terrain has one triangle. The EMPTY is explicitly non-mesh.

The deliberate defect mesh reports edge (0,1) with more than two incident faces, loose edge (5,6), loose vertex 7, three connected components and boundary branches at vertices 0/1. It was not repaired. Open strip boundaries are reported as geometry, not automatically defects. Naming matches are candidates only; actual collision behavior, purpose and geographic fidelity remain unverified. See the committed expected JSON for exact arrays and all object-level expectations.

Original-before, original-after and inspected-copy-after SHA256 values were identical:

| Fixture | SHA256 |
|---|---|
| Road001 | `eef64a1747f1618238994cea802598116ac3856a88afb2ea4fa6288333bb1372` |
| RTP scene | `c6b391abacd9662a8fb54bd241beb89ca35f1c59c036e30f47474b0e86f5a648` |

The denied scene inspection also retained that exact scene hash. These hashes identify this run's files; newly saved Blender fixtures may have different binary hashes and require fresh trusted-host approval.

Accepted ENG-002 regression also passed actual create/save/reopen verification and its coordinate-corruption negative case (exit17, errors=[coordinates]). Positive workspace: `artifacts/eng003/rba-eng002-iiay5imm`; negative: `artifacts/eng003/rba-eng002-6xylm_u1`. All eleven recorded checks passed in the positive case. Reopened geometry produced actual top/perspective PNG and SVG wireframe evidence there; these are projections of actual geometry, not rendered-material or driving-quality evidence.

## Tool discovery and experiments

Cloud factory inventory executed successfully; eight factory-enabled modules and fourteen static bundled metadata candidates were recorded without importing unknown add-ons. Fifteen built-in RNA operator schemas were captured in `docs/engineering/BLENDER_BUILTIN_RNA.json`. This is not the CEO's add-on inventory. Exact Edge Tools, LoopTools and UniV module versions, licensing, installations and headless compatibility remain unknown pending authorized local inventory.

The fixed synthetic built-in UV experiment ran in actual Blender. First attempt failed exit17 with 'No selected faces': background Follow Active Quads requires explicit UV selection as well as face selection. The corrected experiment selects UV loops/edges and passed exit0, matching eight independently expected UV coordinates and preserving geometry. Cube Projection also produced eight finite UV pairs without geometry changes; artistic UV quality/scale is not qualified. Evidence: `artifacts/eng003/builtin-uv-r0dbiyaz` (failure) and `artifacts/eng003/builtin-uv-9bpg9idb` (success). Inventory evidence: `artifacts/eng003/inventory-39_zj3b6`.

A development setup attempt using uninstalled global Python failed to import rba before any Blender execution; using the existing installed `.venv-test` corrected it. No failed trial is counted as qualification.

The [tool registry](../docs/engineering/RTP_TOOL_REGISTRY.md) and JSON specify thirteen proposed records with inputs, context, parameters, effects, authorization, validation and failure conditions. The [add-on analysis](../docs/engineering/RTP_ADDON_INTEGRATION.md) separates built-in operations, deterministic equivalents, dedicated future tools and deferred third-party work. None is an active autonomous mutation tool.

## Security limitations and remaining work

This boundary is qualified only for known, freshly generated synthetic fixtures. Blender file parsing is not an OS sandbox; external resource checks happen after opening, so disabled autoexec does not prove hostile-file safety. Filesystem race windows, same-user permission changes, linked-resource parser behavior, hard CPU/memory/disk/network isolation and escaped descendants remain limitations. POSIX process-group timeout cleanup was tested; Windows taskkill cleanup remains best effort and actual Blender Windows behavior is unqualified. See [security documentation](../docs/engineering/PROTECTED_BLENDER_BRIDGE.md). Production and arbitrary files remain blocked.

Stored geometry only: no evaluated modifiers, texture inspection, simulator behavior, width/camber inference without section correspondence, or real-world accuracy claims. Partial unsupported fields are explicit. Fixture-specific independent checks provide qualification for these scenes, not all possible Blender files.

No CEO workstation access was available. Windows Blender, exact local tools/add-ons/licenses, RTP candidate file metadata, local workspace creation and craftsmanship inspection remain outstanding. No production project was opened, copied or uploaded. The [local handoff](ENG-003_LOCAL_HANDOFF.md), [onboarding procedure](../docs/engineering/RTP_WORKSTATION_ONBOARDING.md) and unapproved Windows manifest template specify prerequisites, scoped permissions, commands, evidence paths and CEO decisions. A separately reviewed Windows candidate/profile is required; Windows Python CI is not Windows Blender qualification.

Recommended ENG-004: qualify Windows and approved built-in/add-on candidates; strengthen OS containment and process/resource controls; introduce checkpoints/rollback and scoped external approvals for protected synthetic mutation before any agent write tools. Obtain exact CEO approval for private benchmark copies and licenses before craftsmanship inspection. Hakone lower road construction remains deferred.

## GitHub review and CI

Review PR: https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/5 (open, not merged).

[GitHub Actions run 49227119598](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49227119598) passed on report-bearing commit `d7df95b822cd1b5f0699c054713c4e5642e3be27`. Live job logs confirm Ubuntu Python 3.12.14: 47 tests, OK (1.492 s); Windows Python 3.12.10: 47 tests, OK (2.321 s). Installed entry-point doctrine checks passed on both. Windows inventory explicitly reports no reviewed binary pinned and no automatic downloads. Actual Blender qualification above ran in Cloud separately from CI. This subsequent CI-record-only documentation update does not change the tested implementation; its final CI status is also recorded in the PR.

Configured remote fetch/push and the existing Codex GitHub connection both worked. The application PR-attachment helper did not return and was cancelled; the GitHub PR itself is successfully open at the link above.

## Changed files

- `.gitignore`
- `README.md`
- `bridge/__init__.py`
- `bridge/blender/create_scene.py`
- `bridge/blender/environment_inventory.py`
- `bridge/blender/inspect_scene.py`
- `bridge/blender/test_builtin_uv.py`
- `bridge/contracts.py`
- `bridge/fixtures/rtp_scene001_expected.json`
- `bridge/geometry.py`
- `bridge/host.py`
- `bridge/process.py`
- `bridge/script_pins.json`
- `bridge/validation.py`
- `docs/engineering/BLENDER_BUILTIN_RNA.json`
- `docs/engineering/PROTECTED_BLENDER_BRIDGE.md`
- `docs/engineering/RTP_ADDON_INTEGRATION.md`
- `docs/engineering/RTP_TOOL_REGISTRY.json`
- `docs/engineering/RTP_TOOL_REGISTRY.md`
- `docs/engineering/RTP_WORKSTATION_ONBOARDING.md`
- `docs/engineering/WINDOWS_LAB_MANIFEST.template.json`
- `pyproject.toml`
- `reports/ENG-003_LOCAL_HANDOFF.md`
- `reports/RTP_BLENDER_ENVIRONMENT_INVENTORY.json`
- `reports/RTP_BLENDER_ENVIRONMENT_INVENTORY.md`
- `scripts/check_bridge.py`
- `scripts/inspect_fixture.py`
- `scripts/inventory_local_addons.py`
- `scripts/prepare_bridge_fixtures.py`
- `src/rba/__init__.py`
- `tests/test_bridge.py`
- `reports/ENG-003_COMPLETION_REPORT.md` (this report)
