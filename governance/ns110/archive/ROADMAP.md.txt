# RBA engineering roadmap
North Star v1.0.0 ratified 2026-12-14. This is an evidence-gated plan, not a completion claim. Mark items complete only with reviewed evidence. Preserve independent Codex smoke-test branch.

## 01 — Foundation (v0.0.1)
- [x] CEO mission and 41-article North Star ratified (Sessions 01–05).
- [x] First operational target selected: Hakone Turnpike, lower course road layout.
- [x] GitHub repository and ChatGPT read access verified.
- [ ] Foundation branch review and CEO merge authorization.
- [ ] Repository access/visibility and protection policy configured and verified.
- [ ] ENG-001 architecture, package, reproducible tests and report reviewed.
## 02 — Engineering lab (v0.0.2)
- [ ] Codex cloud sandbox setup and smoke evidence reviewed.
- [ ] Pin Blender and Python versions; local Windows compatibility.
- [ ] Synthetic fixtures and CI; headless Blender creates, saves, reopens and validates mesh.
## 03 — Protected Blender bridge (v0.1)
- [ ] Read-only inspection, geometry and scene metrics, standardized views.
- [ ] Isolated workspace, fail-closed authorization, tool allowlist, checkpoints and rollback before agent writes.
- [ ] Controlled write API and tests for protected objects/files, path escape and crash recovery.
## 04 — Road construction (v0.2)
- [ ] Seed, boundary extraction, exact widths, anchor/axis interpolation, variable cross sections.
- [ ] Adaptive quads, elevation/banking, existing-road connections, normals/seams/triangulation checks.
- [ ] Visual-to-physics derivation and UV profiles; validate synthetic straights, S-bends, hairpins.
## 05 — Geospatial (v0.3)
- [ ] Licensed data providers and provenance ledger; coordinate transforms, DEM and alignment.
- [ ] Adaptive stations, obstruction candidates, uncertainty states, overlay/deviation checks.
## 06 — Agent harness (v0.4)
- [ ] Model adapter, read-only doctrine, typed registry, bounded planning loop, state and reports.
- [ ] Persistent approvals, phase gates, dependency graph, three-attempt rule, budget, stop/pause/recovery.
## 07 — QA and learning (v0.5)
- [ ] Independent quality checks, export preflight, correction recording, approved lessons and unseen regression tests.
- [ ] Report generation, critical failure gates, invalid request tests and restart tests.
## 08 — Management and operational qualification (v0.6–0.7)
- [ ] CEO authorization interface, scope and revision checks, team intake, method proposal review.
- [ ] Full synthetic road-layout build and local Windows Blender qualification.
- [ ] Simulator export/drive checks when applicable; inspect real reference rights.
## 09 — First assignment (v0.9)
- [ ] Confirm exact lower Hakone Turnpike endpoints, direction, reference package, approved working copy, scope, budget and CEO execution authorization.
- [ ] Inspect, plan, construct and validate road layout only; submit recoverable file and evidence for review.
- [ ] Resolve defects and obtain CEO acceptance; no automatic expansion or next stage.
## 10 — Production expansion (v1.0 and later)
- [ ] Qualify primary infrastructure, walls/terrain, guardrails, immersive features and vegetation individually.
- [ ] Complete required simulation qualification and CEO release approval.
- [ ] Expand only with approved scope; continually improve via tested Codex changes.

Prioritize the smallest working safe road-layout vertical slice. Do not require every future feature before the first supervised pilot; all safeguards relevant to that pilot are mandatory.
