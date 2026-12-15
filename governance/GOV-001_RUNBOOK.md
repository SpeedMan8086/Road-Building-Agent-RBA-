# GOV-001 • Inactive verification and release runbook

No live command, deployment endpoint, effective date, CEO signature or change
of authority is provided. North Star v1.0.0 remains active. The permanent CEO
physics restriction supersedes broader construction language. Keep PR #11
and the current read-only dispatcher intact.

## Rehearsal boundary

Only disposable CI test fixtures use the code under governance. No CLI
accepts a release, key, path, URL, command, graph or policy. Test code acts as
a synthetic issuer, a separate custodian and a verifying worker. Trust these
roles and clean test-runner code. Treat release content, contradictory
metadata, incoming signatures, staged bytes, paths and pointer as untrusted.
The simulation models tampering and interruption. A hostile administrator,
compromised Python process or same-user code that replaces both verifier and
witness can defeat it. It cannot authenticate a real person.

| Trust item | Current mechanism | Required production owner |
| --- | --- | --- |
| Reviewed baseline | Installed 1.0.0 pins, exact PR #11 digest, reconstructed proposal and independently matched bundle hash | Security reviewer with offline signed bootstrap and immutable verifier |
| Issuance | Disposable in-memory Ed25519 test signer generated in each Linux test | CEO-controlled hardware signer with verified independent enrollment |
| Verification | Pinned public bytes from operator, separate EVP verification context | Locked verification service and independently provisioned public trust store |
| Floor and history | Separate private SQLite journal and operator-retained digest across verifier restarts | Independent nonrollback counter and append-only audit service |
| Authority clock and revocation | Host clock and test operator revocation sets | Trusted time, signed revocation service and incident owner |
| Enforcement | Fixed read-only graph gate and temporary pointer only | Separate deployment supervisor outside agent credentials and filesystem |

No new crypto installation. Linux uses the OpenSSL 3 EVP functions already
linked to CPython's standard TLS module via typed ctypes bindings. Explicit
Ed25519 key generation, raw public key export, one-shot signing and verification
use the library. Only ephemeral test key handles exist, freed on context exit.
The verifier requires 32 public bytes and 64 signature bytes. Unavailable
symbols or an unsupported backend cannot authorize a switch. The native ABI
and OpenSSL distribution require separate production review. Windows has no
approved rehearsal backend. Signature and switch tests there are skipped.

The only signed message is the ASCII domain separator RTP/GOV-001/REHEARSAL-ONLY/v1
followed by one zero byte and the exact canonical JSON bytes. Sorted keys,
compact separators, ASCII escapes, no NaN, at most 32768 bytes. Re-encoding and
comparison to the exact expected envelope reject duplicate keys, type changes,
unknown fields and substituted paths. The proposal's null fields remain
ineligible. Schema 1 binds synthetic decision and scope, public key fingerprint,
validity up to 600 seconds, previous digest, increasing sequence, both hash
sets, release, policy, package, code and operator review and recovery references.
The initial previous digest covers canonical active pins. Later links hash the
previous signed body. Historical signatures are checked without restoring
expired privileges. Active authority and all new approvals require current
validity and revocation checks.

## Rehearsal states

1. Verify live bytes and installed pins, exact proposal Git blob, 19 line
   changes, archive, candidate inventory, names and byte hashes. The initial
   private pointer represents read-only v1.0.0. No live checkout changes.
2. Authenticate before reserving the next sequence. SQLite BEGIN IMMEDIATE
   and FULL synchronous commit record staging in the separate custody root.
   This consumes the sequence even on failure. The operator holds a digest
   of every sequence, phase, signed body and signature hash.
3. Copy only reviewed names into a new numbered private stage. Flush files,
   atomically replace and sync containing directories. Mark files owner
   read-only. Deny links, extra files, mixed releases or unsafe permissions.
   Repeat signature, inventory and code checks at transition boundaries.
4. Replace the lab pointer atomically, revalidate and mark published only
   after verification. A pointer alone never authorizes. The three switch
   faults straddle replacement and final journal confirmation. A fresh
   verifier must check journal, witness, pointer and bytes. Missing trust,
   pending publication, mismatch or revocation means read-only quarantine.
5. Preserve the prior snapshot and interrupted stage. The operator marks
   quarantine. A distinct signed recovery grant must reference the consumed
   head and advance the sequence. Recovery stages the exact verified candidate,
   never a prior privilege set. No automatic resume. Maximum 16 attempts per
   lab. All artifacts are temporary. Sanitized digests survive in evidence.

These are controlled exceptions and process restarts. No sudden power loss,
malicious filesystem races, independent service outage or host reboot was
qualified. SQLite and pointer are separate commit domains. A mismatch blocks
use. If the independent witness is lost, freeze and investigate. Never
initialize an operational floor from a repository, copied DB or backup.
The tests use one trusted writer. Concurrent publication and durable custody
through a custodian restart remain unqualified.

Only a signed inspection scope can permit a modeled read of an independent
visual component. All writes are denied. Recompute undirected reachability,
including reverse dependency uses, at every gate. Block unknown or missing
classifications, physics, aliases and shared meshes. No traversal confers
permission to edit. A trusted inventory of actual Blender dependencies is
still needed. This model grants no access to a production scene.

## Proposed real release procedure • requires separate authority

1. PM freezes a candidate commit and inventory. Require protected main and
   release branches, independent code-owner and security approvals, dismissal
   of stale reviews, passing exact-head Linux and Windows checks, restricted
   merge actors, no force pushes, deletion or administrator bypass. Require
   separately approved protected deployment environments. No settings changed.
2. An independent security officer verifies CEO identity out of band and
   witnesses hardware generation. Bind the public fingerprint, role, algorithm,
   sequence range and expiry to an offline root. Provision trust independently
   on a dedicated host. Keep backup recovery under separate dual custody.
   Rotation requires reviewed successor enrollment and old-key revocation.
   On loss freeze publication, revoke through the offline root, invalidate
   outstanding grants and audit all intervening releases. Never request private
   material from the CEO or transfer it to Git or the agent.
3. Separate offline signing CLI, read-only verifier service and minimal
   installation supervisor. No signer, administrator token, writable code,
   trust store, governance mount or process launch capability for the model.
   Authenticate narrow IPC requests. Pin bootstrap and policy independently,
   use immutable images, no-follow directory handles, isolated accounts,
   quotas, process supervision and no network except approved trust services.
4. Obtain explicit authenticated CEO authorization for exact version, release
   bytes, predecessor, sequence, decision, scope, effective time, expiry,
   rollback and deployment. Independently verify signatures and clock. PM
   verifies hashes and regression evidence. Security checks an external
   monotonic floor and revocations. No proof means no switch.
5. For Windows review binary hashes and signing chain, ACLs, reparse points,
   isolated service account, Job Objects, crypto backend, write-through
   semantics and verified backups. Exercise failure points on an isolated
   machine including power interruption and independent operator restart.
   Require independent guard inventory and post-reopen checks before any
   future operational tooling. Windows Python CI cannot certify this profile.
6. Only a separately authorized deployment owner may publish a verified
   immutable slot, advance the external witness and recheck startup and
   every consequential transition. Record reviewer, actual time, hashes,
   health evidence and outcome in external audit storage.
7. On failure the incident owner halts work and quarantines both slots.
   Preserve logs, previous good bytes and floor. Prior bytes are inspection
   evidence only. Security compares independent audit and counter backups,
   checks revocations and resolves the failure. PM reviews recovery tests.
   Require a new CEO-signed forward recovery above the floor and a separate
   deployment decision. Never restore old privileges or lower the floor.
