# STAB-001 • Independent review package • HOLD

Issue #14 remains the master ledger. Engineering submits corrections for PM verification only. No acceptance, deployment, candidate activation, production access, release or merge. No roadmap advancement. All tests below used isolated disposable engineering fixtures. This integration branch is for qualification only. Do not merge it.

## Reconciled inputs and evidence

Active main 04c98be74963094f7e7599cd1ed0f0bf177ece74 includes the management status update after the directive baseline 57dc975. PR #11 524338907a7417741baa96bd4bd675953ff3e369 has no changes to its bundle or historical tests here. PR #12 31596c567bfdbbb44ac97f5f3177460bfc20dfb2 is unchanged. The #13 historical review was 4c1a44a99565197c78afed1db046e41c5cca5b6e.

On codex/stab-001-qualification, applied git diff --binary 04c98be...REV through git apply --index in order for 31596c5, 5e66909, 11b5a24 then 0ef21eb. Independent edits to mutation/script_pins.json cover containment, lab contracts and store respectively. No overlapping digest, changed doctrine pin, dependency or merge commit. The earlier 5a11e10 overlay completed the fixed runners but predates the additional store correction and is superseded. Final tested code fd65f4778cbc8da0637a9503604e621cdeddb1c7. Only reports follow it, including the separate submissions' evidence. Use git diff --name-status 04c98be HEAD for the combined inventory. STAB-001_QUALIFICATION.json records full heads, tree, raw hashes, job IDs, per-case file hashes, validation PIDs and recovery comparisons. CI for this report head belongs in #14 to avoid self-reference.

| Reviewed scope | Local installed Linux 3.12.14 pass / skip | Actions Linux pass | Windows 3.12.10 pass / skip | Workflow |
|---|---:|---:|---:|---|
| main 0.3.0 | 144 / 0 | — | — | baseline |
| #12 0.3.1 | 169 / 0 | 169 | 165 / 4 | 49434125784 PM record |
| #13 7dc4ccf | 159 / 9 | 168 | 155 / 13 | 49451306485 |
| #15 dfa7823 | 147 / 0 | 147 | 143 / 4 | 49451437343 |
| #16 8521ae7 | 148 / 0 | 148 | 144 / 4 | 49451590957 |
| combined fd65f47 | 191 / 9 | see ledger | see ledger | separate check |

Windows skips four platform cases covering POSIX private modes, worker restrictions, seccomp and parent death where applicable. Nine more tests require Linux OpenSSL EVP symbols. The local 3.12.14 binding lacked those symbols. Supplementary system Python 3.13.5 with OpenSSL 3.5.7 passed all 200 combined source tests without skips. The package supports 3.12 only. System interpreter execution does not extend package support.

## Reproduction

From each fresh checkout build the repository package offline using installed setuptools 84.2.1. Use an empty private output directory per run. No external package acquisition. Raw logs and Blender artifacts remain private in the respective ignored artifacts/stab directories. IDs, clock values, signatures, Blender file hashes and log hashes are run-specific. Compare invariants and semantic tolerances across runs.

```sh
mkdir -pm700 artifacts/stab
SOURCE_DATE_EPOCH=1700000000 python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/stab .
python -m venv .venv-stab
.venv-stab/bin/python -m pip install --no-index --no-deps artifacts/stab/*.whl
.venv-stab/bin/python scripts/check.py
.venv-stab/bin/rba --repository .
PYTHONPATH="$PWD/src:$PWD" /usr/bin/python3 scripts/check.py
out="$PWD/artifacts/stab"
py=.venv-stab/bin/python
"$py" scripts/check_blender_lab.py --output-parent "$out" --blender /usr/bin/blender
config=$("$py" scripts/prepare_bridge_fixtures.py --output-parent "$out" --blender /usr/bin/blender)
"$py" scripts/check_bridge.py --host-config "$config"
for suite in mutation construction boundary products geo references
do
  "$py" "scripts/check_$suite.py" --output-parent "$out"
done
```

The final run scheduled independent suites in three lanes. All nine scripts exited zero on Debian Blender 4.3.2+dfsg-2, embedded Python 3.13.5. ENG-002 rejected altered coordinates with exit 17. ENG-003 independently inspected both fixtures and denied the negative worker. ENG-004 includes controlled host exits, worker interruption and deliberate corruption. ENG-005–009 used unchanged fixed regressions including historical ENG-007 only. Across 38 transactions, 28 remained awaiting review and 10 verified recovery. Rehashed checkpoints against actual source files, compared saved candidates to recorded digests and independent validator input, and compared each recovered file to its checkpoint and reopened semantic revision to its request. No automatic promotion. Controlled interruption does not demonstrate genuine power-loss survival.

ENG-009 reopened irregular, hairpin and provisional candidates. Maximum inverse grid residuals were 1.715e-6, 1.526e-6 and 1.145e-7 m respectively, all locks preserved. The provisional result still requires review. Worker 16457 produced the corrupt candidate. Validator 16491 rejected Protected_Sentinel changes. Process 16540 verified the recovered source revision and byte identity. Both receipt hashes and canonical revisions are recorded. Synthetic numbers establish no field accuracy.

## Findings and bounded assurance sweep

Engineering owns each corrective implementation. PM owns independent reproduction. No additional permission is required for synthetic review. Reproduction steps, oracle-first history, severity, impacts and deny cases appear in the linked reports. No accepted test was replaced.

- STAB-01/02 P0 READY FOR INDEPENDENT REVIEW. See [GOV corrective record](GOV-001_COMPLETION_REPORT.md). Covers malformed journal and graph, extra schema, row bounds, missing storage, predecessor, revocation, sidecars and held publication. Truncation already denied. No production authorization bypass established.
- STAB-03a–c READY FOR INDEPENDENT REVIEW. See [signed record set](STAB-003_REVIEW.md). Revoked-row replay and hidden unfinished work P0, database recreation P1. External witness and trusted identity remain BLOCKED. Preserve incompatible historical lab databases offline.
- STAB-04a/b READY FOR INDEPENDENT REVIEW. See [reader evidence](STAB-004_REVIEW.md). Aliased file preflight P0 and numeric/depth control P1. Static byte cap already worked. OS isolation remains BLOCKED. The mutation wrapper applies 16 MiB file, 60 CPU seconds, 4 GiB address space, zero core, seccomp and parent-death limits. Older bridge processes have different controls. Network syscall denial, bounded output and private permissions do not isolate a hostile parser or enforce a complete disk quota.
- STAB-09 P1 READY FOR INDEPENDENT REVIEW within this sweep. Traced installed CLI through typed summary dispatch and per-call doctrine verification. No operational write route. Reviewed fixture/code hashes, approval consumption and replay, source/copy checks, storage bounds, checkpoint and recovery paths. Reviewed boundary correspondence, signed width/crossfall, seam, topology and lock checks, product material/loop checks, grid nodata, receipt lineage and uncertainty. #12 rechecks fixed bytes and grants and compares saved samples, directional UVs and locked values on independent reopen. No separately reproduced #12 regression. Unsupported CRS, arbitrary graphs, parser inputs and general road shapes remain unqualified. Passing finite fixtures cannot rule out unknown defects.
- Builds with the fixed epoch produced identical wheel digests within each version across separate trees. The installed wheel contains only the read-only package. Engineering modules run from source. Pip disabled unavailable home cache without affecting offline builds. Tracked-path and private-key/token pattern sweep of the initial overlay found no matching files or signatures. This limited check does not certify repository history or external logs.

## Open decisions and dependencies

1. STAB-03/04 P0 BLOCKED on CEO and platform security approval for the specific witness, identity separation and isolated VM tests in the two review records. Until then no production trust, hostile input or durability claim.
2. STAB-05 P0 BLOCKED. GitHub reports public, main, automatic merge off and admin capability. Connector exposes no ruleset/branch-protection read operation. Owner must supply a sanitized effective-rule export and authorize the intended visibility. Recommend private until public distribution is expressly reaffirmed. Limit writes to named engineers, integration to designated maintainers after independent PM review and separate CEO authorization. Require latest-head Linux and Windows jobs, stale approval dismissal, no direct push, bypass, force, deletion or auto merge. Protect releases separately with reviewed immutable hashes and restricted secrets. CI uses read-only contents, commit-pinned actions and no persisted checkout credential. Setuptools is version-pinned but lacks a reviewed artifact hash. Hosted runner images change. Request reviewed build-tool hashes, runner provenance, secret scanning and private retention with owner-approved deletion schedule before release. No administrative settings changed.
3. STAB-06 P1 BLOCKED. Linux Cloud has no authorized Windows endpoint. CEO must approve a named local operator, exact private lab root, Blender/Python executable paths, versions and SHA-256, specific metadata-only add-on roots and fixed synthetic fixtures. Use docs/engineering/WINDOWS_LAB_MANIFEST.template.json and existing workstation onboarding and ENG handoffs. Restrict writes to new synthetic_fixtures, logs and engineering_artifacts under that root. Inventory Edge Tools, LoopTools, UniV, UV and exporter manifests without imports. Review license, dependencies and exact operator scope separately. Only after profile approval use a separate Windows qualification branch for process containment, independent reopen, recovery and governance crypto checks. No Windows Blender, local add-on or production access claim.
4. STAB-07 P1 BLOCKED. JP-P01 F **NOT RUN**. [Source profile and distinct requests A/B](../docs/engineering/ENG-009_PILOT.md) retained. Official documentation attempts returned CONNECT 403. Require authorized dated terms and schema review, exact zero-fee DEM5A edition, coverage and rights and independent licensed edge and height controls before acquisition. Require separate hash-specific processing approval. Validate official axis order, CRS, epoch, vertical realization, cell registration, both sides of seams, missing samples, independent held-out controls and uncertainty against preapproved tolerances. Reject contradictory metadata or unsupported conversions. The synthetic XML profile supplies no official-format proof. Terrain alone could qualify only for elevation. No real data retrieved.
5. STAB-08 P1. Current README correctly records the hold. ENG-001 foundation, 002 lab, 003 inspection, 004 protected changes, 005 construction, 006 boundaries, 007 visual/material/UV and 008 synthetic geospatial work retain their limited acceptances. ENG-009 awaits CEO disposition. Physics work remains exclusively CEO-owned, ENG-007A canceled. Proposed separate scheduling redline for AGENTS.md line 13 is “Use only the latest explicitly authorized assignment and any active stabilization hold. No real-world construction is authorized by this file.” For ROADMAP.md sections 01–05 separate accepted Cloud items from unqualified Windows, repository, production and real-data controls and reference the unpinned acceptance ledger for status. Retain the exact #11 physics redlines separately. No changes to archived or live text. CEO ratification and separate pin review required.
6. STAB-10 P0 BLOCKED. PM must independently replay exact heads, platform skips, signatures, recovery, pins, Blender and receipt evidence, and reconcile all outstanding external approvals. Only the CEO may lift the hold after these dependencies are resolved. No deadline or waiver inferred.
