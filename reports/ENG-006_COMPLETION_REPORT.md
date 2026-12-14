# ENG-006 completion report — bounded Cloud synthetic scope

Target package v0.2.1. Submitted for Project Management review; not CEO acceptance,
production deployment, founder-tool equivalence or real-world road qualification.
Tested implementation SHA: `c45dd4832f0be326bdd83d638107acbf328167f0`. Independent mathematical specification and
observations were committed before implementation at `1f909af8074d7380d23324818aedca70d2f2135e`, followed by
`2eaa514e31a15debab8acd810230309febd7f3b4` making the straight-bend/hairpin side counts unequal. Base main:
`c993254` (accepted ENG-005 merge `b338a09`). Branch:
`codex/eng-006-boundary-fitting`. Subsequent report commits do not change tested code.
All thirteen governing documents and existing SHA-256 pins are unchanged and were
compared byte-for-byte with main. The production dispatcher remains read-only.

## Capability results and actual Blender execution

All eight required groups are demonstrated in their bounded synthetic contracts:

| Group | Implementation / actual evidence |
| --- | --- |
| A independent boundary fit | BoundaryFit, linear and shape-preserving cubic; unequal independent observations in asymmetric/S/hairpin candidates |
| B asymmetric widths | Fixed-left +0.4 m right adjustment in separate fixed-Z and fixed-bank saved candidates; locked components protected |
| C correspondence | Explicit branch/station survey frame, unequal inner/outer sampling, independent width/skew/length measurements; wrong branch and crossing denied |
| D irregular controls | S-bend bump/depression and sharp grades retained; Axis_H/Axis_V source edits independently verify XY-only/Z-only changes |
| E elevation/camber | Independent left/right Z, positive/zero/negative crossfall; supplied center/bank constraints checked against locked endpoints |
| F continuation | Rotated/translated protected approach, original vertex/face prefix retained, shared edge, exact stored seam equality; mismatch blocked |
| G deviations | Independently reopened left/right residual statistics, held-out oracle comparison, width/bank/seam/coverage and profiles |
| H provisional | Missing right Z between reliable anchors remains provisional/review-required in saved/reopened evidence ledger; conflicts block |

Seven positive plans constructed and saved actual Blender candidates and reopened
in separate Blender processes. All remain awaiting_review. The eighth transaction
is actual protected-sentinel corruption, rejected and recovered. Source hashes,
checkpoint/candidate/recovered hashes, separate worker/verification PIDs, validation
results and artifact sizes are recorded in [structured evidence](ENG-006_QUALIFICATION.json).
No mocked call substitutes for these Blender results.

## Actual topology and adaptive comparison

Lengths below are reference-axis plan lengths, not boundary lengths, global X or
a claimed surveyed road midpoint. The protected continuation row describes the
new fitted reference axis; its mesh also includes the 4 m protected approach.
Lengths use a labeled 4096-panel XY approximation.

| Plan | Reference length m | Mesh stations | V/E/Q/T | Max boundary error m | Uniform quads | Quad reduction |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| asymmetric_bank | 41.415926 | 35 | 70/103/34/68 | 0.009642541 | 96 | 64.58% |
| asymmetric_z | 41.415926 | 35 | 70/103/34/68 | 0.009642541 | 96 | 64.58% |
| continuation | 41.415926 | 36 | 72/106/35/70 | 0.009525112 | 97 | 63.92% |
| hairpin | 56.548666 | 73 | 146/217/72/144 | 0.008141361 | 128 | 43.75% |
| irregular_s | 40.944135 | 26 | 52/76/25/50 | 0.008693298 | 86 | 70.93% |
| partial | 30.000000 | 11 | 22/31/10/20 | 0.000000115 | 60 | 83.33% |

Uniform comparison samples the independent analytic reference at <=0.5 parameter
units plus the same controls. It is a numerical baseline, not another Blender
execution or an identical fitting workload. Both are checked against the same
0.04 m boundary/width envelope. Adaptive density preserves all one-sided controls;
no target polygon count overrides fidelity. Reference checks use 257 stations plus
all observation controls, not a proof of continuous error for arbitrary curves.

All qualified strips have one connected component, positive face/triangle areas,
upward normals, valid face ordering, no detected duplicate/crossing boundary vertices,
no loose elements and no non-manifold edges. V=2N, E=3N-2, Q=N-1 and T=2Q were
independently checked on actual reopened meshes. General multi-lane crowned cross
sections and arbitrary overlapping surfaces are outside this bounded strip contract.

## Independent deviation measurements

Meters below compare actual mesh interpolation with the held-out analytic reference,
not just input-point fitting residuals. P95 is nearest-rank. Complete signed lateral,
vertical, closest-segment, width/bank and coverage statistics are in the JSON summary.

| Plan/side | Maximum | Mean | RMSE | P95 | Anchor deviation |
| --- | ---: | ---: | ---: | ---: | ---: |
| asymmetric_bank/left | 0.007823648 | 0.002635837 | 0.003614117 | 0.007453725 | 8.79e-07 |
| asymmetric_bank/right | 0.009642541 | 0.003236686 | 0.004438624 | 0.009186655 | 0 |
| asymmetric_z/left | 0.007823648 | 0.002635837 | 0.003614117 | 0.007453725 | 8.79e-07 |
| asymmetric_z/right | 0.009642541 | 0.003235727 | 0.004438623 | 0.009186655 | 1.83e-08 |
| continuation/left | 0.007823891 | 0.002635807 | 0.003613977 | 0.007453344 | 1.81e-06 |
| continuation/right | 0.009525112 | 0.003196263 | 0.004384663 | 0.009076702 | 1.66e-06 |
| hairpin/left | 0.005753804 | 0.002581293 | 0.003105731 | 0.005655336 | 1.53e-06 |
| hairpin/right | 0.008141361 | 0.003651106 | 0.004392325 | 0.008020071 | 1.1e-06 |
| irregular_s/left | 0.008480952 | 0.003221817 | 0.003822355 | 0.006848093 | 8.75e-07 |
| irregular_s/right | 0.008693298 | 0.003182899 | 0.003805920 | 0.006904394 | 1.71e-06 |
| partial/left | 0.000000115 | 0.000000066 | 0.000000072 | 0.000000110 | 1.14e-07 |
| partial/right | 0.000000105 | 0.000000055 | 0.000000062 | 0.000000095 | 9.54e-08 |

[Cross-section measurements](ENG-006_SECTIONS.csv) contain actual transverse width,
plan separation, 3D edge length, longitudinal skew, elevation difference, bank,
independent reference-axis offsets and center Z at every output station. These
quantities are not interchangeable. Raw right-boundary differences from the original
observations in the two width-edit cases are intentional authorized changes and are
reported separately from fitting residual after adjustment. Left anchors are fixed;
right Z is locked only in fixed-Z mode. No verified right lock is silently overridden.

[Boundary overlay](eng006_visuals/irregular_s_boundary_overlay.svg),
[hairpin top view](eng006_visuals/hairpin_top.png),
[continuation perspective](eng006_visuals/continuation_perspective.png),
[elevation profiles](eng006_visuals/irregular_s_elevation_profiles.svg) and
[cross-sections](eng006_visuals/irregular_s_cross_sections.svg) derive from actual
reopened geometry. All six road plans have top/perspective PNGs and SVG boundary,
elevation and cross-section evidence. These are data projections, not interactive
Blender viewport screenshots or conceptual illustrations.

## Provisional evidence and denial results

The partial fixture has missing right Z at parameter15, bounded by verified Z at
10 and20. Linear interpolation is explicitly authorized for that property only;
no numerical uncertainty range or confidence percentage is fabricated. The candidate
retains `provisional`, the gap and supporting observation links after saving and
reopening; [persisted ledger](ENG-006_EVIDENCE_LEDGER.json) records this evidence.
Observed right-component coverage is 0.933333;
reference comparison coverage is 1.0 because the independent synthetic oracle is
known. Full oracle coverage does not turn missing input into an observation.
All generated stations are derived or provisional, never falsely labeled surveyed.

Eight explicitly labeled pure-Python preflight negative cases block missing elevation
without authority, conflicting verified gap data, ambiguous hairpin branch, reversed/
crossing boundary, paint-as-asphalt, duplicate/conflicting identity, incompatible
protected seam and excessive sampling. These are not Blender executions. Additional
unit cases cover nonfinite/malformed records, impossible radius/width, unsupported
units, axis locks, elevation/camber contradiction and uncertainty metadata tampering.

## Authorization, recovery and integrity

Shared ENG-004 transaction/checkpoint/recovery engine; exact ENG-006 typed request,
evidence digest, source hash/semantic revision, tool version, plan and creation/
selection/axis scope, uncertainty policy, limits, nonce, expiry and one-use budget.
Trusted issuance is synthetic engineering authority, not production CEO identity.
Stale, expired, revoked, replayed and altered requests are rejected. There is no
accepted state or automatic promotion; candidates cannot authorize/accept themselves.

The deliberate fixed worker moved an unrelated protected sentinel vertex Z by
0.25 m. Independent Blender validation rejected it with exit17 and
`protected_object:Protected_Sentinel`; failed candidate preserved. Recovery copied
the checkpoint to a separate file and independently reopened it for exact semantic
comparison. Byte and semantic integrity both passed:

- Source/checkpoint SHA-256: `afe39fdc1c888b710d18a4eecc37040cbfb1f1610ed29a7d22b885711672c1a9`.
- Recovered SHA-256: `afe39fdc1c888b710d18a4eecc37040cbfb1f1610ed29a7d22b885711672c1a9`.
- Recovered semantic revision: `7be375770e919845a4b77e07964c8a6695f4fe46777f1d7f1cdce441116761e8`.
- Quarantined candidate SHA-256: `59fecdf5e059781c7b175da2f4b6c202d813ab12be837cf974a5f9ef6f7ff998`.
- Successful continuation candidate SHA-256: `f16900a1e422445111a84c7d59a5d88aeb79528d05f5b48c1cc815d10cc9afac`.

Canonical local artifact root: `artifacts/eng006/eng006-ot_dzpso`. Every candidate/checkpoint/recovery and
verification artifact has a size/hash entry in the structured summary. Authority
keys and binary .blend projects remain ignored local storage; Cloud lifetime is not
permanent archival storage. Sanitized reference definitions and actual visuals are
committed. No proprietary RTP assets or private workstation details were uploaded.

## Commands, tests and regressions

From repository root, using the existing pinned Cloud executable/profile:

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/eng006/wheels .
.venv-test/bin/python -m pip install --no-index --no-deps artifacts/eng006/wheels/rtp_rba-0.2.1-py3-none-any.whl
.venv-test/bin/python scripts/check.py
.venv-test/bin/python -m pip check
.venv-test/bin/python -m compileall -q src boundary construction mutation scripts tests
.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng006
.venv-test/bin/python scripts/prepare_bridge_fixtures.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng006
.venv-test/bin/python scripts/check_bridge.py --host-config /workspace/Road-Building-Agent-RBA-/artifacts/eng006/eng003-qaa5wc_b/host_config.json
.venv-test/bin/python scripts/check_mutation.py --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng006
.venv-test/bin/python scripts/check_construction.py --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng006
.venv-test/bin/python scripts/check_boundary.py --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng006
git diff --check
```

Local result: **114 passed, zero skipped**, preserving all original91. Offline
wheel/install, dependency consistency, compile and whitespace checks passed.
Controlled unit doubles remain labeled; actual contained-worker permission and
parent-death/seccomp tests execute real OS processes, not Blender geometry.

Actual ENG-002 construction and negative coordinate case passed. ENG-003 road001,
rtp_scene001 and worker-limit denial passed. ENG-004 both positive fixtures,
corruption, worker timeout and three host-exit/restart recovery cases passed.
ENG-005 primitives, interpolation, S-bend, hairpin, Touge and protected corruption/
recovery passed. Existing regression commands use the same modified launcher.
Final ENG-006 actual run passed all seven positives plus corruption/recovery and
eight preflight denials on the exact implementation commit.
GitHub [run 49281474029](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49281474029) passed on head
`15bbab18b34bbbac801bf853278b4182b1dddedf`: Linux Python3.12.14, 114 passed;
Windows Python3.12.10, 110 passed and4 skipped. Skips: Linux seccomp/resource,
Linux parent-death, POSIX private-key mode and Linux worker artifact mode. Installed
entry-point doctrine checks passed on both. PR [#8](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/8)
remains open; final report-only head CI is linked from the PR.
Windows Blender execution remains unavailable; skipped platform tests are not passes.

## Environment, provenance and security

Restricted Codex Cloud, Debian13 Linux x86_64, existing Python3.12.14; 3 visible
processors with 2-core cgroup quota, 8GiB memory, approximately7.2GiB available
workspace storage at check. Workspace/tmp writes permitted; only GitHub hosts
allowed by enforced network policy. CEO Windows PC is not connected. No local GPU
or simulator qualification is claimed. No new dependencies, add-ons, paid calls,
geographical downloads or network permissions were introduced.

Blender4.3.2, embedded Python3.13.5, preinstalled Debian4.3.2+dfsg-2;
`/usr/bin/blender` SHA-256
`0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`.
Build hash/date/time Unknown; original installation archive checksum/transaction
unavailable. This is executable identity, not attestation of all system libraries.

Preserved fixed scripts, binary/code pins, no shell request interface, disabled
autoexec, bounded paths/link rejection, wall/CPU/memory/output/artifact limits,
seccomp socket/process-group denial, cleanup and parent-death handling. Added
worker umask077; a real contained subprocess created mode0600 under an initially
permissive host umask. Same-user key custody and worker filesystem access remain;
this does not create a separate principal or complete sandbox. Prior Cloud namespace
uid-map restrictions and Landlock ENOSYS remain unresolved. No host controls were
bypassed. File races, journal rollback, descendant supervision, sampled disk bounds
and sudden power-loss durability remain production blockers. Existing recovery
regressions demonstrate explicit process-fault points, not all host failure modes.

## Findings, limitations and next work

The initial test module needed the explicit repository import path used by the
existing engineering tests. A later negative-summary test exposed exception
wrapping that replaced the correct paint-edge rejection with a generic diagnostic;
LabError is now preserved while malformed constructors remain normalized. Actual
geometry was not accepted incorrectly. Both development labs and their evidence
are retained; the final fresh run passed. No failed or skipped qualification was
silently counted successful.

Bounded limits: explicit known survey correspondence, supported reference-frame
families, at most128 input records and256 quads, Z-only provisional gaps up to10
parameter units, one quad across the section, known synthetic sources only. Unknown
branch pairing, missing horizontal evidence, attributed mesh append, general
point-cloud fitting, arbitrary plans, real-world accuracy and LoopTools equivalence
are not qualified. Shape-preserving interpolation does not establish global spatial
accuracy. Oracle sampling and topology checks have finite numerical resolution.
No mandatory bounded Cloud deliverable is intentionally deferred; generalized,
Windows/add-on and production-security qualification remain outstanding.

See [local handoff](ENG-006_LOCAL_HANDOFF.md) for permissions, reviewed Windows
profile, installation/add-on metadata and exact synthetic execution prerequisites.
Recommended ENG-007: qualified visual-road materials/UV and separately inspected
visual-to-physics derivation, with independent preservation and export/simulator
tests where authorized. In parallel establish reviewed Windows containment and
real approval custody. Exact production project copies and founder add-on comparison
require separate authorization. No Hakone construction is authorized or started.

## Complete changed-file inventory

- `README.md`
- `boundary/__init__.py`
- `boundary/blender/corrupt.py`
- `boundary/blender/inspect.py`
- `boundary/blender/mutate.py`
- `boundary/blender/operations.py`
- `boundary/blender/source.py`
- `boundary/contracts.py`
- `boundary/fixtures/QUALIFICATION.md`
- `boundary/fixtures/observations.json`
- `boundary/fixtures/oracle.py`
- `boundary/geometry.py`
- `boundary/host.py`
- `boundary/plans.py`
- `boundary/qualification.py`
- `boundary/script_pins.json`
- `boundary/store.py`
- `boundary/validation.py`
- `boundary/visuals.py`
- `docs/engineering/BOUNDARY_RECONSTRUCTION.md`
- `docs/engineering/RTP_TOOL_REGISTRY.json`
- `docs/engineering/RTP_TOOL_REGISTRY.md`
- `mutation/containment.py`
- `mutation/script_pins.json`
- `pyproject.toml`
- `reports/ENG-006_COMPLETION_REPORT.md`
- `reports/ENG-006_EVIDENCE_LEDGER.json`
- `reports/ENG-006_LOCAL_HANDOFF.md`
- `reports/ENG-006_QUALIFICATION.json`
- `reports/ENG-006_SECTIONS.csv`
- `reports/eng006_visuals/asymmetric_bank_boundary_overlay.svg`
- `reports/eng006_visuals/asymmetric_bank_cross_sections.svg`
- `reports/eng006_visuals/asymmetric_bank_elevation_profiles.svg`
- `reports/eng006_visuals/asymmetric_bank_perspective.png`
- `reports/eng006_visuals/asymmetric_bank_top.png`
- `reports/eng006_visuals/asymmetric_z_boundary_overlay.svg`
- `reports/eng006_visuals/asymmetric_z_cross_sections.svg`
- `reports/eng006_visuals/asymmetric_z_elevation_profiles.svg`
- `reports/eng006_visuals/asymmetric_z_perspective.png`
- `reports/eng006_visuals/asymmetric_z_top.png`
- `reports/eng006_visuals/continuation_boundary_overlay.svg`
- `reports/eng006_visuals/continuation_cross_sections.svg`
- `reports/eng006_visuals/continuation_elevation_profiles.svg`
- `reports/eng006_visuals/continuation_perspective.png`
- `reports/eng006_visuals/continuation_top.png`
- `reports/eng006_visuals/hairpin_boundary_overlay.svg`
- `reports/eng006_visuals/hairpin_cross_sections.svg`
- `reports/eng006_visuals/hairpin_elevation_profiles.svg`
- `reports/eng006_visuals/hairpin_perspective.png`
- `reports/eng006_visuals/hairpin_top.png`
- `reports/eng006_visuals/irregular_s_boundary_overlay.svg`
- `reports/eng006_visuals/irregular_s_cross_sections.svg`
- `reports/eng006_visuals/irregular_s_elevation_profiles.svg`
- `reports/eng006_visuals/irregular_s_perspective.png`
- `reports/eng006_visuals/irregular_s_top.png`
- `reports/eng006_visuals/partial_boundary_overlay.svg`
- `reports/eng006_visuals/partial_cross_sections.svg`
- `reports/eng006_visuals/partial_elevation_profiles.svg`
- `reports/eng006_visuals/partial_perspective.png`
- `reports/eng006_visuals/partial_top.png`
- `scripts/boundary_lab.py`
- `scripts/check_boundary.py`
- `src/rba/__init__.py`
- `tests/test_boundary.py`
