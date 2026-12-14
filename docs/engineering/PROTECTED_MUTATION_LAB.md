# ENG-004 protected synthetic mutation laboratory

Version 0.1.1 adds an engineering-only workflow. The production `rba.tools`
dispatcher remains read-only. Only locally generated, registered `road001` and
`guard001` fixtures are accepted. No production files, uploaded Blender projects,
model execution, third-party add-ons or general geometry tools are authorized.

## Trusted operator procedure

Use the accepted Cloud candidate and the existing isolated Python environment.
No new Python dependencies or installation scripts are required. If the isolated
venv lacks the build backend, build with the existing global setuptools 84.2.1
and install the resulting wheel offline:

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir artifacts/eng004/wheels .
.venv-test/bin/python -m pip install --no-index --no-deps artifacts/eng004/wheels/rtp_rba-0.1.1-py3-none-any.whl
```

```sh
.venv-test/bin/python scripts/mutation_lab.py prepare --output-parent /absolute/existing/artifact-directory
```

Preparation prints a new private lab root. It runs accepted ENG-002 construction,
creates a sentinel variant, independently inspects both, and registers exact file
hashes and semantic revisions in the signed trusted store. Substitute that root:

```sh
.venv-test/bin/python scripts/mutation_lab.py issue --lab /absolute/lab-root --fixture road001 --synthetic-operator SYNTHETIC_ENGINEER_ENG004 --request-output /absolute/lab-root/request.json
.venv-test/bin/python scripts/mutation_lab.py execute --lab /absolute/lab-root --request /absolute/lab-root/request.json
.venv-test/bin/python scripts/mutation_lab.py recover --lab /absolute/lab-root
.venv-test/bin/python scripts/mutation_lab.py revoke --lab /absolute/lab-root --approval-id APPROVAL_ID
```

Issuance is a separate **trusted human-mediated engineering step**. The synthetic
issuer label is not a CEO login or credential. The command requires access to the
private authority store; do not expose issuance, revocation, the key or the host
CLI to an untrusted model. Qualification scripts exercise that trusted role only
for explicitly authorized synthetic regression assignments. Requests cannot mint
approvals, supply paths, choose scripts, change limits or authorize themselves.

For the complete actual Blender qualification, use a fresh root:

```sh
.venv-test/bin/python scripts/check_mutation.py --output-parent /absolute/existing/artifact-directory
```

## Approval and journal trust

`authority/synthetic.key` contains a random 256-bit HMAC key, created exclusively
with mode 0600 in a mode-0700 directory. It is ignored by Git and never passed to
Blender, serialized in requests, printed, or inherited through environment values.
The SQLite store uses FULL synchronous transactions, signed records and an HMAC
history chain with a signed head. Scope binds schema, operation, fixture, exact
input SHA256, semantic revision, object name, stations 4/5/6, vertices 8–13, exact
spans 6.7/7.2/6.8, limits, nonce, issuer, expiry (maximum one hour) and one execution.

Atomic claim consumes approval and creates the durable transaction together.
Unknown, malformed, altered, expired, revoked, consumed, mismatched or conflicting
approvals fail closed. Advancing transaction states rechecks authorization inside
the same SQLite transaction. OS advisory execution locks reject concurrent hosts;
SQLite additionally serializes claims. Consumption survives process restart.
Journal bounds are 256 records, 2048 events and 16 MiB database/sidecar files;
capacity exhaustion requires trusted engineering archival/review, never automatic
deletion of evidence.

This is integrity verification under **trusted same-user host/key custody**.
It is not production CEO authentication, hardware-backed signing, an external
monotonic ledger or tamper-proof storage. An attacker with the key can forge data;
restoring an entire older store/key snapshot is not independently detectable.
A separate principal/key service and externally anchored state are future work.

## Geometry contract and independent verification

The only mutation changes transverse Y span, not perpendicular road width or
chainage. Stations 4/5/6 get Y pairs (6.35,-0.35), (8.60,1.40), (10.40,3.60) within
1e-5 m. Their original X/Z and all unselected vertex coordinates remain identical
at stored precision. Cross-sectional Y centers remain within the stated numerical
tolerance. Since Z differences are locked, crossfall angles change deliberately.

The precommitted JSON expectation is separate from the worker formula. The fixed
worker reads one approved isolated input and writes one new candidate. A different
Blender process reopens that candidate and snapshots stored data. The verifier
normalizes only the six allowed Y coordinates, then requires equality with the
pre-edit stored snapshot. It independently checks complete coordinate/edge/face
oracles, positive face/triangle areas, upward normals, incidence/connectivity and
counts. Object scalar RNA properties, custom scalar metadata, transforms, collection
memberships, materials and safe node metadata, mesh attributes, UV loops, modifier
scalar settings and protected sentinel geometry remain unchanged. Unsupported
objects, animation, constraints, shape keys and external resources are rejected;
this is a bounded synthetic schema, not universal Blender semantic coverage.

Derived normals, areas and topology metrics are separate from stored data. Source
qualification checks units and identity transforms. The sentinel has a protected
quad, custom property, material, UVs, transform, collection and modifier. Unit
cases cover changes to each category; an actual corrupt worker alters a sentinel
vertex and must be rejected by the independent Blender verifier.

Blender's ordinary save may discard zero-user materials. The fixed writer therefore
uses `bpy.data.libraries.write` with explicit scene/object/mesh/material/collection/
world/node-group IDs and `fake_user=False`. It never changes fake-user flags to
mask loss. The resulting actual .blend is independently reopened as a main file.
UI/session state is not part of this synthetic geometry preservation contract.

## Checkpoints, review and recovery

Source files under `sources/` are never overwritten. Each transaction has a unique
private directory and exclusive checkpoint copy, worker candidate and verification
records. Copies are fsynced and hash-checked; directory entries are fsynced on
POSIX. Read-only file modes are defense in depth, not immutability against the owner.

States: authorized -> checkpoint_verified -> executing -> candidate_saved ->
independently_validated -> awaiting_review. There is no accepted state or promotion
API. Error/interruption -> failed -> recovery_verified, or blocked if recovery
cannot establish integrity. Each transition, request, approval snapshot, failure,
process command/PID/output, file hash and semantic validation is retained.

Recovery never resumes mutation or reuses approval. It retains failed candidates
in their original transaction location as quarantined evidence and copies the
known checkpoint into a new exclusive `recovery-*` directory. A fresh Blender
process verifies the recovered file semantically and byte hashes must equal the
source/checkpoint. Missing/changed checkpoints, changed source, corrupted journal
or contradictory verifier results block recovery. Re-running recovery never
promotes an incomplete or validated-but-unreviewed candidate. Interrupted recovery
copies are retained and a new exclusive recovery attempt is used.

The qualification includes actual Blender candidate construction followed by
bounded timeout termination, and deliberate host exit at checkpoint, candidate
save and before review. Host timing faults are labeled as such. These tests do not
establish all possible power-loss/filesystem failure modes or the full production
three-attempt manager; regression transaction identities remain durable.

## Enforced containment and limits

Linux mutation stages execute through a fixed launcher with the pinned Blender
binary, fixed scripts, factory startup, disabled autoexec, no UI loading, isolated
configuration/home/temp and sanitized environment. Code and doctrine pins are
verified around stages. Subprocess commands use argument arrays, no shell.

The launcher installs real seccomp denial of socket/socketpair/connect/bind/listen/
accept, setsid/setpgid and ptrace, inherited by Blender descendants. It imposes
RLIMIT_FSIZE 16 MiB, RLIMIT_CPU 60 seconds, RLIMIT_AS 4 GiB and no core files.
No privileges are requested. Failure to install these controls denies the stage.
The host additionally limits wall time to 60 s, combined output to 1 MiB, report
size to 2 MiB, individual artifacts to 16 MiB and a stage/transaction workspace to
96 MiB and 256 entries. Mesh/object/attribute counts are bounded in the snapshot.
Polling monitors storage and kills the process group on overflow. Vanishing
atomic-save temporary files are tolerated; surviving entries are checked again.
Total-byte limits are sampled, not a disk quota, so brief overshoot remains possible.
Existing report/artifact paths, links/junctions, traversal, alternate streams and
nonregular files are denied. Source/checkpoint/candidate hashes are rechecked at
stage boundaries; same-user races remain possible between checks.

The existing shared bounded-process transport gained optional storage monitoring;
its prior callers and tests are unchanged. Actual Linux group cleanup and socket/
group denial are tested. A hard host kill while a child is running may still leave
a child until another supervisor intervenes; recovery after host timing faults is
qualified only at the stated completed-stage points. No general daemon supervisor,
Windows Job Object, cgroup quota, or complete hostile-process sandbox is claimed.

Bubblewrap probe failed because uid-map setup is read-only. Landlock syscall probe
returned ENOSYS. No filesystem namespace was established and no OS restrictions
were bypassed. Blender can still read files available to its Unix user and write
outside its lab if fixed trusted code is compromised. Seccomp blocks sockets, not
all conceivable IPC/data access. Synthetic fixtures and trusted scripts remain
mandatory; arbitrary or production files are prohibited. Autoexec disabled and
hashes are not a complete security sandbox.

## Windows and future work

Current execution requires the reviewed Linux binary/profile and supported Linux
containment. Windows Python CI checks portable contracts/store/recovery logic, not
Blender. No approved Windows binary/profile or CEO workstation was connected.
See `reports/ENG-004_LOCAL_HANDOFF.md`. ENG-005 may add bounded deterministic road
tools only after review of this harness, with stronger principal/filesystem
isolation, authentic approval custody and further platform qualification planned.
