# North Star 1.1.0 review candidate • inactive

Review only. The 13 archive files contain the exact v1.0.0 bytes. Strip
the final .txt suffix for logical paths in release.json. The candidate
uses exactly the 19 [proposal](../../docs/engineering/ENG-008_DOCTRINE_PROPOSAL.md)
replacements at the recorded Git blob. Historical records and dates stay
archival. The live v1.0.0 integrity set and narrower CEO physics exclusion
remain in effect. No authority to activate this artifact.

1. Compare both trees and the old and proposed SHA-256 sets. Independently
   reproduce on Linux and Windows. Run python scripts/check.py including
   test_ns110_candidate. Its digest is a review fixture only. The synthetic
   dependency test denies writes and traverses alias dependencies. It is
   not deployed enforcement.
2. Before any release require authenticated CEO signature over exact version,
   digest, prior release, decision, effective date and monotonic sequence.
   Record reviewer, deployment commit and rollback owner separately. Nulls
   in the proposal must never pass activation.
3. In a separate authorized release, stage complete immutable text and
   trusted package together. Pin decisions and enforce permanent no-physics
   policy outside the agent. Check signatures and minimum version against
   independent storage, recheck shared dependency closure before execution
   and compare protected snapshots after reopening. Test clean startup,
   mixed files, replacement pins, expired approvals and downgrade attempts.
4. Switch atomically only after independent review and explicit authorization.
   On failure stop operations, preserve logs and restore last verified image
   in read-only quarantine with the CEO exclusion retained. Never decrease
   the version floor. Resume only with separately approved forward recovery.
