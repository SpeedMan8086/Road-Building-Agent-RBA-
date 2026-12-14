# ENG-005 local handoff

Cloud engineering uses Debian 13, Python 3.12.14 and existing Debian Blender
4.3.2 (embedded Python 3.13.5). The CEO's Windows workstation is not connected.
Windows Blender, local inventory, Edge Tools, LoopTools and UniV qualification
remain outstanding. No production project or third-party add-on was opened,
installed, executed or transferred.

Follow `docs/engineering/RTP_WORKSTATION_ONBOARDING.md` and the existing reviewed
platform-profile procedure. Required permissions: scoped read-only installation/
add-on metadata inventory and a dedicated non-overwriting synthetic lab directory.
Keep executable paths, private inventory, licensing information and local assets
in private storage. Do not export preferences or scan unrelated personal files.

1. Locate Blender through authorized installation records/directories. Record
   version, build, embedded Python, executable hash and installation provenance.
2. Inventory approved add-on metadata without importing unknown modules. Record
   exact module/version/license/source/operator context where available; report
   unknowns. Do not run unapproved add-ons or change production preferences.
3. Obtain review of a separate Windows Blender manifest and containment profile.
   Current Linux seccomp launcher is not Windows-compatible; a reviewed equivalent
   is a prerequisite, not an option to disable containment.
4. In an isolated approved lab, install the dependency-free package using the
   pinned Python 3.12 build procedure; run `python scripts/check.py`. Linux-only
   seccomp/parent-death and POSIX key-mode tests legitimately skip on Windows.
5. After implementing/reviewing the Windows execution profile, run the existing
   ENG-002, ENG-003 and ENG-004 commands from their handoffs, then
   `python scripts/check_construction.py --output-parent <absolute-lab-artifacts>`.
   Expected: five plans awaiting_review and protected_corruption recovery_verified;
   qualification.json status passed, source/checkpoint/candidate/recovered files,
   independent process reports and wireframes. Preserve failure evidence.
6. Compare source and checkpoint hashes, reopened numerical metrics and recovered
   semantic revision with the Cloud report. Report Windows results separately.

CEO decisions still required: approved lab location, reviewed Windows binary/
profile, exact add-ons permitted for execution, and exact production project copies
for future inspection. No production access is inferred from synthetic success.
Recommended next steps are platform containment/authority qualification and scoped
boundary fitting after management review of ENG-005; Hakone construction remains
unauthorized. Public reports must contain sanitized findings only.
