# Proposed RBA architecture
Status: management baseline for ENG-001; no runtime implemented.
CEO -> ChatGPT manager -> Codex engineering (GitHub branches, cloud sandbox, local Windows tests) -> versioned RBA harness -> Blender bridge -> isolated project copies. The RBA is a persistent application, not Codex itself.

Start small: Python package, typed commands and CLI, deterministic tools, test fixtures and headless Blender process. Model integration later (API with separately managed credentials/billing; provider adapter). Suggested SQLite for project/attempt/approval/evidence ledger, JSON for tool contracts; pin versions after compatibility testing. Interactive Blender panel and remote management API are later additions, not assumed existing.

Components and trust boundaries:
- Doctrine loader: read-only North Star and approved profiles; validate version and hashes on startup and major decisions. Model cannot modify source of authority.
- Policy gate: independently validate identity, scope, phase, resource limits and permitted operations before tool dispatch. Fail closed. Use isolated OS/process permissions and allowlisted commands; no arbitrary model code.
- Blender bridge: separate process, read-only inspection then controlled write operations with main-thread-safe integration if interactive. Inspect and save verified working copies only.
- Geometry library: deterministic anchors, axis-constrained interpolation, variable width/cross sections, quads, elevation/banking, visual-to-physics derivation, UVs and boundary extrusion.
- World model: stable IDs, chainage, coordinate frame, left/right boundaries, stations, source evidence, confidence and geometry revisions. Dependency graph links road to derived surfaces/infrastructure.
- Validation: independent geometry checks, reference comparison, export preflight and later simulator validation.
- State: approvals, stage transitions, attempts, checkpoints, blocked areas, reports, correction records and approved lessons. Persist through restart.
- Runtime: bounded observe/plan/execute/validate/correct loop; stop on budget, denial, escalation or review gate. No self-approval, autonomous deployment or self-modification.
- Management: initially human-mediated CLI/reports and GitHub review. Authenticated management interface later. ChatGPT cannot be assumed to control the local PC or dispatch Codex automatically.
- Reference providers: source-independent permission-aware ingestion; approved datasets only; no unauthorized extraction or uploads.

Test layers: unit math and policy; synthetic mesh fixtures; pinned Blender headless integration; crash/restart and malicious/invalid request tests; local Windows verification; simulator acceptance. Distinguish each kind of evidence.
