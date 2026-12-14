# ENG-005 completion report — Cloud synthetic scope

Submitted for Project Management review, not CEO acceptance or production deployment.
Tested implementation: `1a0722415f81f3813a72f48abdbedd9d568ea026` (v0.2.0). Independent acceptance specification
committed first: `dfe2b66ad964f258cffd97e2cf9f4059cfc060b3`. Base main: `238f980`.
Subsequent report-only commits do not change tested implementation. Dedicated branch:
`codex/eng-005-road-construction-engine`. No merge performed. All thirteen pinned documents were additionally compared
byte-for-byte with current main and matched their existing SHA-256 pins.

## Implementation and actual qualification

All six foundational groups have unit and actual Blender-backed evidence. The
fixed primitives plan qualifies ordinary and translated/rotated seeds, anchored
and midpoint 3D lengths, horizontal widths with locked elevation or preserved
bank, positive/negative/zero fixed-width banking, and graded/turning terminal
extrusion. Independent reopened primitive coordinate error is at most
3.49e-7 m, within 1e-5 m. Seed topology is 4/4/1/2 (V/E/Q/T); the three-face
extension is 8/10/3/6, sharing seam vertices.

The interpolation plan edits only vertices 4 and 5 of each dedicated source strip.
Horizontal cubic expected 2.7638483965, measured 2.7638483047 m; horizontal linear
expected 1.7142857143, measured 1.7142856717 m. Vertical cubic expected 1.6362371947,
measured 1.6362371445 m; sharp/linear expected 1.4285714286, measured 1.4285714626 m.
Locked coordinates and verified anchors remain unchanged. Cubic is shape-preserving
Hermite, not a qualified LoopTools replacement.

The protected Touge composes seed, terminal extrusion and banking over adaptive
analytic sections. It preserves the original four vertices, face and edge semantics
and shares the protected terminal edge. It includes straight, corner, S-bend,
hairpin and exit, with variable width, elevation and both crossfall signs.
Interpolation is separately qualified on actual Blender source geometry. No
Hakone references or final hardcoded course vertices are used.

| Course | Length m | Stations | V/E/Q/T | Max chord error m | Uniform quads | Quad reduction |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| s_bend | 61.416203 | 25 | 50/73/24/48 | 0.016492301 | 66 | 63.64% |
| hairpin | 78.539816 | 65 | 130/193/64/128 | 0.008583397 | 82 | 21.95% |
| touge001 | 220.444955 | 122 | 244/364/121/242 | 0.016466504 | 229 | 47.16% |

Both adaptive and <=1 m uniform sampling satisfy the same 0.025 m acceptance
limit; the uniform baseline is more accurate, not numerically identical.
Touge uniform chord error is 0.005633377 m. Adaptive
maximum vertex error is 4.91718583e-06 m, width deviation
5.62316584e-06 m, elevation deviation 2.05126227e-07 m,
station bank deviation 1.46819611e-07 rad, interpolated bank deviation
6.46953698e-05 rad and anchor deviation
3.74009515e-06 m. Density is 0.548890 quads/m.
There is one connected component, no loose elements, positive face/triangle areas,
upward normals and no detected crossing edges or duplicate vertices. Boundary
and interior counts are 244 and 120. Independent reference sampling uses 33 points
per interval. This is finite numerical qualification, not a proof for arbitrary
curves or real geographical fidelity.

See [top-view evidence](eng005_visuals/touge001_top.png) and
[perspective evidence](eng005_visuals/touge001_perspective.png). These are wireframes
computed from independently reopened Blender vertices/edges, not screenshots of
an interactive viewport. S-bend and hairpin views are included alongside them.

## Authority, preservation and recovery

The existing ENG-004 journal, one-use approvals, checkpoints, fixed workers,
independent verification and recovery are reused through a fixed adapter. Exact
source hash/revision, plan parameters, creation/selection scope, locks, expiry and
resource limits are externally issued by a clearly synthetic issuer. Successful
candidates remain awaiting_review. Production dispatcher remains read-only.

The actual negative worker changed the protected sentinel vertex Z by 0.25 m.
Independent Blender verification rejected `protected_object:Protected_Sentinel`
(exit 17); the failed candidate was preserved. Recovery is a separate file, with
byte-level and independently reopened semantic equality to the checkpoint.

- Source/checkpoint SHA-256: `c5ac33a798c42a05379b3cc2d1b804e1e56a3f38ab0a96f5f63b701d09c91001`.
- Recovered SHA-256: `c5ac33a798c42a05379b3cc2d1b804e1e56a3f38ab0a96f5f63b701d09c91001`.
- Recovered semantic revision: `cc61c7b7237ba8c32c86c836fdd8f0c9dfb39a84b3a506ce1fcb5489afc43e54`.
- Failed candidate SHA-256: `89a4b532ce9d09e294ed2737aa5eb49cd10dfe8a99deb6bb9bbfa9c427f83bd0`.
- Touge candidate SHA-256: `a6efe0bed162c8cc9218ec3e54540ef4cd2b0e6a1d157ea2414f0dd7e27c7332`.

All file hashes, sizes, transaction identities, separate worker/verification PIDs,
measurements and recovery paths are in [structured evidence](ENG-005_QUALIFICATION.json).
Canonical local artifacts: `artifacts/eng005/eng005-7prrw3_t`. Private authority keys and `.blend` binaries
remain ignored local artifacts, not public repository content. Reproduce them with
the qualification command; Cloud storage lifetime is not permanent archival storage.

Original vertex/face prefix is preserved; Blender edge index remapping is compared
by endpoint identity and stored properties. Unknown append attributes are denied.
Automatic texture-space bounds change with mesh bounds only when automatic mode
remains enabled; these are derived values, explicitly documented. The append
fixture has no UV/material/modifiers; attributed append editing remains deferred.
Unrelated material, UV, modifier, transform, collection and scene-unit data on the
protected sentinel and source scene are compared unchanged.

## Commands and regression results

Run from the repository root. Output parent below is the absolute checkout path.

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/eng005/wheels .
.venv-test/bin/python -m pip install --no-index --no-deps artifacts/eng005/wheels/rtp_rba-0.2.0-py3-none-any.whl
.venv-test/bin/python scripts/check.py
.venv-test/bin/python -m pip check
.venv-test/bin/python -m compileall -q src construction mutation scripts tests
.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng005
.venv-test/bin/python scripts/prepare_bridge_fixtures.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng005
.venv-test/bin/python scripts/check_bridge.py --host-config /workspace/Road-Building-Agent-RBA-/artifacts/eng005/eng003-wk4w1imk/host_config.json
.venv-test/bin/python scripts/check_mutation.py --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng005
.venv-test/bin/python scripts/check_construction.py --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng005
git diff --check
```

Local suite: **91 passed, zero skipped**, including all original 70. New tests cover
math, exact construction scopes, stale/replayed/revoked authority, protected
metadata, created transforms, invalid topology, nonfinite inputs, sampling/axis
constraints, private key modes and actual Linux parent-death behavior. Existing
controlled doubles cover malformed subprocess data, limits and transaction faults;
they are not substituted for actual Blender evidence. Offline wheel/install,
dependency consistency, compile and whitespace checks passed.

Actual ENG-002 positive and coordinate-corruption rejection passed. ENG-003 both
fixtures and actual worker-limit denial passed. ENG-004 road001/guard001, protected
corruption, worker timeout and host process exits after checkpoint/candidate/before
review all passed, including recovery in a new process. These shared-harness tests
exercise restart recovery; ENG-005 additionally demonstrates actual corruption and
recovery for its constructed candidate. Sudden power loss is not qualified.

Final ENG-005 run on the implementation commit passed primitives, interpolation,
S-bend, hairpin, Touge and protected corruption/recovery. No skipped Blender tests
are represented as passing. GitHub [run 49268957473](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49268957473) passed on PR head
`e0e9e0dc687318b17c9a073dd0fb647dec6e06ac`: Linux Python 3.12.14, 91 passed;
Windows Python 3.12.10, 88 passed and 3 skipped (Linux seccomp, Linux parent-death,
POSIX private-mode tests). Both installed entry-point doctrine checks passed.
PR [#7](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/7) remains open.
This CI evidence update changes reports only; its final head CI is linked from the PR.

## Environment and provenance

Codex Cloud Linux, Debian 13, x86_64; Python 3.12.14; existing Blender 4.3.2,
embedded Python 3.13.5, Debian package 4.3.2+dfsg-2. Executable `/usr/bin/blender`
SHA-256 `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`.
Build hash/date/time report Unknown. Original package archive checksum and install
transaction are unavailable; executable identity is not full dependency attestation.
No new dependencies, add-ons, paid API or network permissions were introduced.
Observed allocation: 3 visible processors, 2-core cgroup quota and 8 GiB memory.
Workspace/tmp writes are permitted; no CEO workstation or production GPU workflow
was accessed. Windows Python CI is separate from Windows Blender qualification.

## Deficiencies and development findings

An initial run denied Blender default selection/sharp-face attributes during
append, as designed for unknown attributes; explicit modeled intrinsic handling
was added. That run also exposed integer versus JSON string histogram keys during
recovery comparison; snapshots are now normalized through JSON before comparison.
The initial failed lab remains preserved (`eng005-r6mq1pyw`). Subsequent fresh runs
passed. One ENG-003 invocation used a relative config path and was rejected before
Blender execution; corrected absolute-path invocation passed. No weakened path gate.

POSIX authority directory/key permissions now reject group/world access. Linux
parent-death SIGKILL is implemented and tested for the immediate worker. Existing
seccomp, resource/output/storage limits and disabled auto-execution remain.
Bubblewrap uid-map setup was blocked by host restrictions; Landlock probe returned
ENOSYS. Same-user key custody, file races, journal rollback, descendant supervision,
sampled storage limits and host-death durability remain production blockers.
No complete filesystem/process security sandbox or CEO authentication is claimed.

Windows Blender and local add-on inventory/qualification are outstanding. See
[local handoff](ENG-005_LOCAL_HANDOFF.md). Rigid 3D bank rotation, arbitrary creation
plans, attributed source extrusion, general boundary fitting, UV/physics/simulator
qualification and founder-tool equivalence are not implemented/qualified. The six
required bounded Cloud synthetic capability groups are implemented and qualified;
this does not authorize real-world geometry or satisfy production security.

Recommended ENG-006: scoped boundary fitting and variable cross-sections with
independent tolerances, alongside reviewed Windows containment and authenticated
approval custody. Obtain explicit benchmark-copy permission before comparison to
founder craftsmanship. Preserve the read-only production dispatcher until separate
operational authorization and security qualification.

## Complete changed-file inventory

- `README.md`
- `construction/__init__.py`
- `construction/blender/corrupt.py`
- `construction/blender/inspect.py`
- `construction/blender/mutate.py`
- `construction/blender/operations.py`
- `construction/blender/source.py`
- `construction/contracts.py`
- `construction/fixtures/QUALIFICATION.md`
- `construction/fixtures/oracle.py`
- `construction/fixtures/specification.json`
- `construction/geometry.py`
- `construction/host.py`
- `construction/plans.py`
- `construction/script_pins.json`
- `construction/store.py`
- `construction/validation.py`
- `docs/engineering/ROAD_CONSTRUCTION_ENGINE.md`
- `docs/engineering/RTP_TOOL_REGISTRY.json`
- `docs/engineering/RTP_TOOL_REGISTRY.md`
- `mutation/blender/snapshot.py`
- `mutation/containment.py`
- `mutation/host.py`
- `mutation/script_pins.json`
- `mutation/store.py`
- `pyproject.toml`
- `reports/ENG-005_COMPLETION_REPORT.md`
- `reports/ENG-005_LOCAL_HANDOFF.md`
- `reports/ENG-005_QUALIFICATION.json`
- `reports/eng005_visuals/hairpin_perspective.png`
- `reports/eng005_visuals/hairpin_top.png`
- `reports/eng005_visuals/s_bend_perspective.png`
- `reports/eng005_visuals/s_bend_top.png`
- `reports/eng005_visuals/touge001_perspective.png`
- `reports/eng005_visuals/touge001_top.png`
- `scripts/check_construction.py`
- `scripts/construction_lab.py`
- `src/rba/__init__.py`
- `tests/test_construction.py`
