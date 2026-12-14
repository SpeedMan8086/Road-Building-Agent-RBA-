# ENG-004 completion report

Status: mandatory Cloud synthetic mutation/recovery qualification completed; submitted for Project Management review, not CEO acceptance. Windows Blender and local add-on/workstation qualification remain outstanding. No production or autonomous construction capability is claimed.

## Implementation and governing integrity

Tested implementation: `e0e09a12c8f324933b0bde1b41c3987f7c95a6d4`, package 0.1.1, branch `codex/eng-004-protected-mutation-recovery`, based on current main `ecfaa0c`. The independent complete coordinate/topology/sentinel expectation was committed first in `d2bd92a`, before implementation and testing. This report and sanitized evidence summary are subsequent documentation commits.

All thirteen governing document pins and NORTH_STAR.md v1.0.0 remain unchanged and verified. Original 47 tests, accepted `lab/` implementation and production dispatcher are unchanged. The existing bounded-process helper gained optional storage monitoring; old calls retain their behavior and pass all prior tests. Its script hash was updated explicitly. New mutation code, fixed worker/verifier, fixture oracle and supporting dependencies have separate reviewed pins.

## Actual environment and provenance

Codex Cloud Linux, not the CEO's Windows workstation. Checkout `/workspace/Road-Building-Agent-RBA-`; Debian 13, x86_64, Python harness 3.12.14, three visible processors/two-core quota and 8 GiB memory cap. Writable engineering roots are `/workspace` and `/tmp`; inherited sandbox restrictions remain in force. Network policy remains restricted to the configured GitHub connection. No credentials, services, remote access, new add-ons, paid calls or dependency downloads were added. No workstation endpoint was available before or after the Cloud environment restart.

Blender `/usr/bin/blender`: **4.3.2**, embedded Python **3.13.5**, installed Debian package `4.3.2+dfsg-2`. SHA256 `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`. Binary identity and actual version probe passed. Build hash/date/time are `Unknown`; original distribution URL/archive checksum remain unavailable. The accepted Cloud candidate was retained.

## Implemented protection

Typed requests permit only `set_transverse_span` on the registered synthetic road object, exact hash/revision, stations 4/5/6 and target spans 6.7/7.2/6.8. A separate trusted operator CLI issues HMAC-integrity-verified synthetic approvals with explicit identity, object/vertex scope, parameters, bounds, expiry, nonce and one-use budget. The private key stays outside requests, workers and Git. SQLite atomically consumes approvals, records state and preserves signed history. OS advisory locks and SQLite transactions reject concurrent/conflicting execution. Expiration/revocation is rechecked at stage transitions. No request may issue approval, save arbitrary files, select scripts or accept a result.

Sources, exclusive checkpoints, candidates and exclusive recovered revisions are separate. Fixed Blender workers produce candidates. Fresh independent Blender processes compare reopened geometry against the precommitted oracle and pre-edit stored semantic snapshot. Only the six authorized Y values are normalized when comparing protected stored data. Successful candidates stop at `awaiting_review`. Failure/restart never promotes them; recovery requires checkpoint/source SHA256 equality and independent semantic equality.

The sentinel variant adds a protected quad, collection, transform, material/UV assignment, custom property and modifier. The deliberately corrupt worker changes a sentinel vertex, is rejected, and retains its failed candidate. Fault scripts are engineering-only and absent from the request and production tool interfaces.

## Commands and test outcomes

From checkout:

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/eng004/wheels .
.venv-test/bin/python -m pip install --no-index --no-deps artifacts/eng004/wheels/rtp_rba-0.1.1-py3-none-any.whl
.venv-test/bin/python scripts/check.py
.venv-test/bin/python -m compileall -q mutation bridge scripts tests src
.venv-test/bin/python -m pip check
git diff --check
.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng004
.venv-test/bin/python scripts/prepare_bridge_fixtures.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng004
.venv-test/bin/python scripts/check_bridge.py --host-config /workspace/Road-Building-Agent-RBA-/artifacts/eng004/eng003-qh49ekme/host_config.json
.venv-test/bin/python scripts/check_mutation.py --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng004
```

Offline build/install succeeded using existing setuptools 84.2.1; installed version is 0.1.1. **70 tests passed locally, zero failures and zero skips** (recorded final run 2.351 seconds). All original 47 remain passing. Compile, dependency and whitespace checks passed. The 23 new tests cover typed contract denials, missing/expired/revoked/replayed/altered/wrong-scope approvals, concurrent locks/claims, journal tampering, revision/source/checkpoint/candidate integrity, exact protected semantics, malformed verifier results, storage/path limits, recovery states and no self-acceptance. Controlled verifier/worker doubles are clearly unit-only; real controlled Python subprocess tests cover storage and Linux seccomp behavior. Original tests retain output/timeout and production-mutation denial coverage.

ENG-002 actual construction/save/reopen regression passed, including the actual negative coordinate case exiting17. Evidence: `artifacts/eng004/rba-eng002-hifkhdli` (positive), `artifacts/eng004/rba-eng002-zisw1tgh` (negative).

ENG-003 actual inspection regression passed for both fixtures, unchanged sources/copies, and actual reduced-object-limit denial exited17. Evidence: `artifacts/eng004/eng003-qh49ekme/qualification.json`; inspector PIDs 5332 and 5360. This is separate from Python CI.

## Final committed implementation: actual Blender qualification

Fresh evidence root: `artifacts/eng004/eng004-3wfbfw74`. All seven cases passed. The structured sanitized [qualification summary](ENG-004_QUALIFICATION.json) records exact source/checkpoint/candidate/recovered hashes, semantic revisions, before/after measurements, commands, elapsed times and process identities. Full private source/authority/journal/artifact data remain in the ignored lab root. No keys or proprietary assets are committed.

| Case | Final state | Blender PID:exit (all recorded stages) |
|---|---|---|
| after_candidate | recovery_verified | 6197:0, 6182:0 |
| after_checkpoint | recovery_verified | 6167:0 |
| before_review | recovery_verified | 6240:0, 6226:0, 6212:0 |
| corrupt | recovery_verified | 6123:0, 6109:17, 6095:0 |
| guard001 | awaiting_review | 6081:0, 6067:0 |
| interrupted | recovery_verified | 6151:0, 6137:-9 |
| road001 | awaiting_review | 6054:0, 6041:0 |

Nominal candidates were actually saved and reopened independently, then left awaiting review. The corrupt sentinel verifier exited17 and recovery reopened the checkpoint successfully. The interruption worker saved an actual candidate, printed its saved marker, then deliberately waited; the host killed its process group after five seconds. Recovery independently reopened a byte-identical checkpoint. Three separate host processes deliberately exited86 after checkpoint, after candidate write and after independent validation/before review. Fresh host processes recovered each durable transaction and replayed approvals were rejected. These are labeled host timing injections, not unplanned power-loss tests or mocked Blender execution.

## Numerical evidence and preservation

Road topology remained **22 vertices, 31 edges, 10 quads, 20 triangles, 22 boundary edges, 9 interior edges, one component, no loose elements and no non-manifold edges**. Every original edge/face index remained unchanged. Face/triangle areas stayed positive and normals upward. Identity transforms and meter units passed. X/Z of all selected vertices, every unselected coordinate and all protected stored metadata remained equal at stored precision. Y centers passed the 1e-5 m tolerance; this is a synthetic numerical tolerance, not geographic accuracy.

| Station | Before Y span m | After Y span m | Y center m | Unchanged delta Z m | Before crossfall deg | After crossfall deg |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 6.399999812 | 6.699999988 | 2.999999911 | 0.399999976 | 3.576334267 | 3.416587995 |
| 5 | 6.600000143 | 7.200000286 | 5.000000238 | 0.500000000 | 4.332313890 | 3.972495783 |
| 6 | 6.500000000 | 6.799999714 | 6.999999762 | 0.360000134 | 3.170067186 | 3.030478095 |

Target Y pairs (6.35,-0.35), (8.60,1.40), (10.40,3.60) passed the independent oracle. The crossfall change is intentional because Z is locked. These spans are measured along fixture Y, not true perpendicular road width; X is not surveyed chainage.

Source identities (identical to every checkpoint and corresponding recovered file):

- `guard001.blend`: `cb6768f76d2fd4687ca380a569a9acbe412c06f8d2fd3ebf17c6a5b9347908f3`, 221332 bytes.
- `road001.blend`: `b5f425d2ca77bbe76d3d72fcc9bd020a6fd46460a497b6d3e3d59f17a4745996`, 451960 bytes.

Each successful transaction contains `worker/candidate.blend`, `verification/snapshot.json`, `validation.json`, process logs and actual reopened-geometry projections under `visual/top.png`, `visual/perspective.png` and SVG equivalents. Recovery artifacts are under exclusive `recovery-*` directories. Projections show measured reopened wireframes; no shaded rendering or simulator qualification is claimed. Failed candidates remain in their transaction worker directory as quarantined evidence, never the active source.

## Development failures retained and resolved

- Initial external-resource guard rejected Blender's generated internal image. It now permits only GENERATED/VIEWER images and still rejects external image sources/libraries/text code.
- Snapshot RNA enum properties lacked `is_array`; subsequent Blender vector values needed explicit recursive conversion to JSON-native values. Fixed using guarded property access and deterministic conversion; source qualification then passed.
- The initial storage monitor treated a temporary file disappearing during Blender's atomic save as a failure. It killed the worker and recovered correctly. Vanished entries now count as absent while surviving entries remain bounded; source/checkpoint hashes still have separate strict checks.
- The first independently inspected candidate lost an unused material through ordinary Blender save. The verifier rejected it and recovery succeeded. The writer now explicitly persists known scene/datablock IDs with `bpy.data.libraries.write`, preserving zero-user materials without changing fake-user flags. The validator was not weakened.
- Direct wheel-building inside the isolated venv failed because setuptools was absent after environment resume. The existing global pinned backend built the wheel offline; the venv installed it without dependency resolution/downloads.

Earlier attempts/evidence remain under `artifacts/eng004/eng004-lfliqa30`, `eng004-ip4xv52t`, `eng004-hcqei9hi` and `eng004-f7hj12rg`. The initial full successful run is retained at `artifacts/eng004/eng004-mlnoaxhw`; the final fresh committed run above includes the SQLite lifecycle correction and is the qualification basis. No failed trial is counted as a pass.

## Security guarantees and limits

Actual Linux seccomp denies socket creation/connection, process-group escape and ptrace for the fixed Blender process and descendants. Actual rlimits cap individual file size16 MiB, CPU60 seconds, address space4 GiB and core dumps0. Host limits add wall time60 seconds, combined output1 MiB, reports2 MiB and sampled stage/transaction storage96 MiB/256 entries. The negative interruption case demonstrated SIGKILL process-group cleanup. The transport storage-limit test uses a real controlled Python process, not Blender.

Bubblewrap's additional namespace probe failed with 'setting up uid map: Read-only file system'; Landlock ABI probe returned ENOSYS. No restriction was bypassed. Inherited Cloud sandboxing remains, but no additional per-transaction filesystem namespace was established. Same-user/key access, TOCTOU races, sampled disk overshoot, entire-store rollback, hard host-death child supervision and full power-loss durability remain limitations. The synthetic HMAC issuer is not production CEO authentication. File modes, hashes and disabled autoexec are not a complete security sandbox. Arbitrary/production files remain prohibited. The bounded snapshot is qualified only for these synthetic fixtures, not every Blender property/type. See [security and operation documentation](../docs/engineering/PROTECTED_MUTATION_LAB.md).

## Windows, local tools and ENG-005

No CEO workstation or approved Windows Blender profile is accessible. Windows Blender execution and exact local Edge Tools, LoopTools, UniV versions/modules/licenses/operator compatibility remain unqualified. No third-party code was installed or executed. Existing built-in/operator research remains available; no new unverified tool adoption is claimed. The [updated local handoff](ENG-004_LOCAL_HANDOFF.md) specifies prerequisites, scoped inventory, private storage and Windows containment/profile review. Windows Python CI does not waive those gates.

Recommend ENG-005 implement small deterministic road seed/span/edge/extrusion/interpolation tools through reviewed scoped contracts and this synthetic recovery harness. First strengthen key custody, transaction filesystem isolation, host-death supervision and platform support; qualify each new operation and preserve control vertices. Real-project copies, production writes, true CEO authentication, simulator tests and autonomous construction require further explicit approval. Hakone lower road construction remains deferred.

## GitHub review and CI

[PR #6](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/6) is open and unmerged. Configured Git remote push and the existing Codex GitHub connection worked. The application attachment helper reported no registered handler; the GitHub PR is accessible directly.

[Run 49258532848](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49258532848) passed on tested implementation `e0e09a12c8f324933b0bde1b41c3987f7c95a6d4`. Live logs confirm Linux Python 3.12.14: 70 passed, zero skips/failures (1.950 s); Windows Python 3.12.10: 69 passed, one explicitly skipped Linux-only seccomp test, zero failures (5.288 s). Both installed doctrine CLI checks passed. Windows inventory explicitly says no reviewed Blender binary is pinned; actual Windows Blender is not qualified. The final report-only commit's CI is also verified in PR metadata.

The initial [run 49258285831](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49258285831) passed Linux but failed Windows cleanup with 11 file-lock errors. SQLite connection contexts commit but do not close; initialization and fault-test connections now close explicitly. Both CI and all seven actual Blender cases were rerun successfully after this correction. No tests were disabled to hide the failure.

## Changed-file inventory

- `README.md`
- `bridge/process.py`
- `bridge/script_pins.json`
- `docs/engineering/PROTECTED_MUTATION_LAB.md`
- `mutation/__init__.py`
- `mutation/blender/common.py`
- `mutation/blender/corrupt.py`
- `mutation/blender/create_guard.py`
- `mutation/blender/inspect.py`
- `mutation/blender/interrupted.py`
- `mutation/blender/mutate.py`
- `mutation/blender/snapshot.py`
- `mutation/containment.py`
- `mutation/contracts.py`
- `mutation/fixtures/span_expected.json`
- `mutation/host.py`
- `mutation/script_pins.json`
- `mutation/storage.py`
- `mutation/store.py`
- `mutation/validation.py`
- `pyproject.toml`
- `reports/ENG-004_LOCAL_HANDOFF.md`
- `scripts/check_mutation.py`
- `scripts/mutation_lab.py`
- `src/rba/__init__.py`
- `tests/test_mutation.py`
- `reports/ENG-004_COMPLETION_REPORT.md`
- `reports/ENG-004_QUALIFICATION.json`
