# Road-Building-Agent-RBA-
This is the Road Building Agent (RBA) Repository, where all code relative to the development of my RBA will be made, tested and posted.

## Current project status — stabilization hold (2026-12-15 JST)

**No new feature engineering is authorized.** See [STAB-001 — project-wide stabilization](engineering/STAB-001.md) for the CEO-directed remediation and qualification hold. This unpinned project status is a management record, not runtime policy or release authority.

- Main engineering package: **0.3.0**, accepted ENG-001 through ENG-008 within their respective demonstrated synthetic scopes.
- ENG-009 candidate 0.3.1 ([PR #12](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/12)): corrective review passed in synthetic scope; CEO acceptance and merge pending, real-world reference pilot outstanding.
- [North Star 1.1.0 candidate (PR #11)](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/11) is inactive; North Star **1.0.0** and all thirteen active integrity pins remain in effect. [GOV-001 (draft PR #13)](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/13) requires corrective and security qualification work.
- Physics-road construction is permanently reserved for the CEO ([binding scope decision](docs/decisions/CEO-2026-12-14-PHYSICS-SCOPE.md)); ENG-007A canceled. Historical physics research is preserved only as fixed evidence, not current operational scope.
- Actual Windows Blender, local add-ons, real-reference pilot and production security are outstanding. Production dispatcher remains read-only. No operational track assignment or deployment is authorized.

## Historical engineering record

The following milestone summaries describe the submissions and lab scope at the time; later CEO decision records and the current status above supersede outdated scheduling or acceptance wording. Historic reports are retained for traceability.

## Engineering baseline (ENG-001)

ENG-001 provides a Python package, verified doctrine loading, a single read-only
`doctrine.summary` tool, and automated tests. All mutation tools are denied.
This is not an operational road-building agent or a complete security boundary.

Read [AGENTS.md](AGENTS.md) and [NORTH_STAR.md](NORTH_STAR.md) before development.
See [development setup](docs/engineering/DEVELOPMENT.md),
[architecture decisions](docs/engineering/ENG-001_DECISIONS.md), and the
[completion report](reports/ENG-001_COMPLETION_REPORT.md).

After installing the package as documented, run from the repository root:

```sh
python scripts/check.py
rba --repository .
```

The first eventual operational assignment is the lower Hakone Turnpike road
layout. Its endpoints, source permissions and execution authorization remain
pending. No construction, deployment or production Blender writes are enabled.

## Blender engineering laboratory (ENG-002)

The engineering-only lab in `lab/` creates, saves and independently reopens the
fixed synthetic Road Test 001. It is separate from the read-only RBA dispatcher.
See [lab setup and limits](docs/engineering/BLENDER_LAB.md) and the
[ENG-002 completion report](reports/ENG-002_COMPLETION_REPORT.md).
ENG-002 used package version 0.0.2; subsequent milestones are described below.

## Read-only inspection bridge (ENG-003, package 0.1.0)

This historical engineering milestone added bounded inspection of two approved
synthetic fixtures, separate from the production tool dispatcher. See
[bridge setup/security](docs/engineering/PROTECTED_BLENDER_BRIDGE.md),
[tool registry proposal](docs/engineering/RTP_TOOL_REGISTRY.md),
[Windows onboarding](docs/engineering/RTP_WORKSTATION_ONBOARDING.md) and
[ENG-003 report](reports/ENG-003_COMPLETION_REPORT.md).
The previous version references above document earlier accepted milestones.

## ENG-004 synthetic protected mutation (0.1.1)

The production dispatcher remains read-only. The separate engineering lab adds
externally issued synthetic approvals, exact station-span modification, persistent
checkpoints, independent Blender validation and restart recovery. Successful
candidates await review; no production geometry or autonomous writes are enabled.

See [lab procedure and security limits](docs/engineering/PROTECTED_MUTATION_LAB.md),
[completion report](reports/ENG-004_COMPLETION_REPORT.md) and
[Windows/local handoff](reports/ENG-004_LOCAL_HANDOFF.md).

## ENG-005 foundational construction laboratory (0.2.0)

The engineering-only construction library provides seeds, dimensional adjustment,
terminal extrusion, constrained interpolation, banking and adaptive quad strips.
Bounded synthetic plans reuse the approval/checkpoint/recovery engine and remain
awaiting review. See [contracts and limitations](docs/engineering/ROAD_CONSTRUCTION_ENGINE.md),
[qualification report](reports/ENG-005_COMPLETION_REPORT.md) and
[local handoff](reports/ENG-005_LOCAL_HANDOFF.md). Production remains read-only.

## ENG-006 boundary reconstruction laboratory (0.2.1)

Independent synthetic asphalt-boundary evidence now drives bounded reconstruction,
asymmetric widths, explicit correspondence and protected continuation. Missing
elevation remains provisional and persisted for review; unresolved evidence blocks
construction. See [contracts and limits](docs/engineering/BOUNDARY_RECONSTRUCTION.md),
[completion report](reports/ENG-006_COMPLETION_REPORT.md) and
[local handoff](reports/ENG-006_LOCAL_HANDOFF.md). Production remains read-only.

## ENG-007 visual-road materials and UV laboratory (0.2.2)

CEO accepted only the demonstrated Cloud synthetic visual-road, material and UV-mapping scope. Historical physics experiments are **not** an RBA deliverable or authority. See the [completion report](reports/ENG-007_COMPLETION_REPORT.md) and [CEO scope decision](docs/decisions/CEO-2026-12-14-PHYSICS-SCOPE.md).

## ENG-008 synthetic geospatial laboratory (0.3.0)

CEO accepted demonstrated Cloud synthetic geospatial processing and visual-road reconstruction. Real reference processing, Windows Blender, local add-ons and production security remain outstanding. See the [completion report](reports/ENG-008_COMPLETION_REPORT.md) and [technical limits](docs/engineering/GEO_REFERENCE.md).
