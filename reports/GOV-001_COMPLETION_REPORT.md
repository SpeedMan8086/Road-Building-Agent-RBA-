# GOV-001 • Inactive governance release rehearsal

Submitted for independent review. **No real release, activation, CEO
authentication, production qualification or deployment.** North Star
v1.0.0 and all thirteen live pins remain active. No version bump,
production dispatcher or settings change. CEO-exclusive physics applies.

Branch codex/gov-001-trusted-release from 57dc975600e621cc60140fedfb4eb8a4ebea619d.
[Independent oracle](../governance/GOV-001_ORACLE.md) committed first at
23fd0c5d0909bd1681bc26c29beca8e46a8daa87. Reviewed evidence copied at
1be8d90d518110ece3e6cc884045c97505cfd8fd using existing blob identities
from draft #11 head 524338907a7417741baa96bd4bd675953ff3e369. No change to #11.
Tested implementation 890725206aa0d18dd1299d3e1aaeb3c3704211f8.
See [audited qualification](GOV-001_QUALIFICATION.json) and
[trust model and release runbook](../governance/GOV-001_RUNBOOK.md).

## Execution

Cloud executor capability negotiation failed. Work used the configured GitHub
connector and actual GitHub-hosted CI. No local checkout run is claimed.
[Workflow 49434528568](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49434528568)
ran python scripts/check.py and rba --repository . after the existing workflow
installed the package. Final report-only head and exact workflow link will be
recorded on the draft PR.

| Host | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: |
| Linux Python 3.12.14 | 155 | 0 | 0 |
| Windows Python 3.12.10 | 145 | 0 | 10 |

Includes the 144 accepted tests, three historical review tests, two portable
governance tests and six Linux rehearsal tests. Windows exclusions cover the
six migration tests plus Linux worker modes, parent death, seccomp and POSIX
key modes. No Windows release, Blender or simulator qualification. No shared
Blender, transaction or production code changed on this branch. PR #12 is
independent, still partial and unmerged. No new physics experiment.

## Findings

**A — Exact reconstruction passed.** The independent reconstruction
verified the proposal Git blob, 19 replacements, 13 old and 13 candidate
byte hashes and the approved release.json digest. Initially the broader
bundle hash differed on Windows despite identical doctrine. A parent
.gitattributes rule now fixes the nested attributes file to LF without
changing the reviewed blobs. Both platforms matched canonical inventory
SHA-256 d79815fd29cd86b4e67569e6d47c3284589c56cabff7f59f1f36ec71b6fe89f3. Staged verification denied
mixed, missing, extra, writable and linked files.

**B — Synthetic verification passed on Linux.** OpenSSL 3.5.5 27 Jan 2026
via the already linked CPython library verified actual Ed25519 signatures.
Ephemeral test signers only. No keys serialized. Checked null proposal,
invalid and foreign signatures, wrong scope, untrusted key, code and pin
substitution, malformed JSON, expired, future and revoked grants and replay.
This exercises cryptographic verification and does not authenticate the CEO.

**C/D — Disposable switch and forward recovery passed on Linux.** Private
staging, exact verification, atomic pointer replacement and separate
journal confirmation. Startup compared the host-held witness and verified
signed history. Negative tests also replaced pointer bytes, altered a
journal signature and truncated the floor. Each interrupted grant was
consumed. Each new interpreter read persisted state with a public trust
snapshot and no signer. No prior pointer alone could authorize operation.

| Interruption | Sequence | Restart PID | Result |
| --- | ---: | ---: | --- |
| before_stage | 1 | 2397 | quarantine |
| during_stage | 2 | 2398 | quarantine |
| after_stage | 3 | 2399 | quarantine |
| before_switch | 4 | 2400 | quarantine |
| during_switch | 5 | 2401 | quarantine |
| after_switch | 6 | 2402 | quarantine |
| Forward recovery | 7 | 2403 | Verified simulation |

The journal and stages lived in disposable CI directories. The structured
record retains signed-body digests, pointer hashes, witness hashes, worker
PIDs, immutable artifact identities and code pins. Private keys, temporary
files and actual release credentials are excluded. Faults were injected
exceptions, not hard power loss. The witness survives worker restarts only
while the independent test operator remains available.

**E — Restrictive model passed.** Approved synthetic inspection is limited
to an independent visual component. Adding an incoming physics dependency
revoked access on the next check. Shared mesh aliases, parents, missing
classifications and mutation or collision operations are denied. Graph
tests preserved inputs. No operational graph discovery or writes.

**F — Deployment readiness remains blocked.** Real identity, hardware
custody, independently persistent rollback floor, platform controls,
power-loss testing, trusted graph discovery and branch administration
remain future work. See the proposed runbook. Do not release on these results.

## Change inventory

The structured reviewed_blobs map lists every preserved archive, candidate,
manifest, metadata file and historical test. Additional files are
governance/.gitattributes, governance/__init__.py, governance/review.py,
governance/ed25519.py, governance/rehearsal.py, governance/GOV-001_ORACLE.md,
governance/GOV-001_RUNBOOK.md, tests/test_gov001.py and the two GOV-001
reports. No live deployment changes.
