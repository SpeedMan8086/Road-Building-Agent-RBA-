# ENG-004 local execution handoff

The active environment remains Codex Cloud Linux. Its shared desktop is not the
CEO's Windows PC. No authorized workstation endpoint, approved Windows Blender
candidate or reviewed Windows execution profile is available. No local projects,
add-ons, preferences or installation settings were accessed or modified.

Cloud work adds synthetic signed approvals, bounded span modification, independent
verification, persistent transaction history, checkpoints and recovery. Exact
qualification results and evidence are in ENG-004_COMPLETION_REPORT.md.

## Remaining local work

1. Use authorized Codex Local or an existing approved workstation session. Follow
   `docs/engineering/RTP_WORKSTATION_ONBOARDING.md` and the ENG-003 local handoff for
   scoped discovery. No whole-drive scans, credentials, browser data or unrelated
   personal files. Record exact executable/build/Python/version/hash/provenance.
2. Select an approved non-overwriting private lab directory. Keep raw inventories,
   approval keys, journals, private paths and Blender artifacts there, not in Git.
3. Run the reviewed static add-on metadata reader on explicitly authorized roots.
   Inventory Edge Tools/controlled extrusion, LoopTools Curve/Relax, UniV/Straight
   and installed built-in UV operator availability. Record unknown modules/licenses
   honestly. Do not import/enable/install unapproved third-party add-ons.
4. Prepare the separate Windows manifest proposal. Review Windows process-tree,
   resource and filesystem containment and key custody. The Linux seccomp launcher
   deliberately has no silent Windows fallback; a reviewed Windows launcher and
   tests are required before actual Windows ENG-004 qualification.
5. With that separate approval/profile in place, run the original Python suite,
   ENG-002 construction/reopen, ENG-003 inspection and ENG-004 nominal/corruption/
   timeout/restart cases in synthetic workspaces. Expected output is explicit
   `awaiting_review` for successful candidates and `recovery_verified` for negative
   cases, with exact recovered/source hashes and independent semantic equality.
   Never label a skipped or unavailable Blender test successful.

Portable commands after isolated package installation:

```powershell
.\.venv-test\Scripts\python.exe scripts\check.py
.\.venv-test\Scripts\python.exe scripts\inventory_local_addons.py --root 'APPROVED_ADDON_ROOT' --output 'PRIVATE_REPORTS\addons_private_inventory.json'
```

After Windows execution support is separately reviewed, the equivalent mutation
procedure is documented in `docs/engineering/PROTECTED_MUTATION_LAB.md`; the current
Linux-only runner must reject it. Preserve Cloud pins rather than replacing them.
The future Windows output layout should retain `sources`, private `authority`,
`transactions/<id>/checkpoint.blend`, `worker/candidate.blend`, verification logs,
`recovery-*/recovered.blend` and the qualification JSON under the private lab.

CEO decisions still required: local lab location, reviewed Blender candidate,
exact add-on/code/license approvals, exact protected benchmark copies and asset
rights before production inspection. No production copy, transfer or modification
is authorized by this handoff. Hakone lower road construction remains deferred.
