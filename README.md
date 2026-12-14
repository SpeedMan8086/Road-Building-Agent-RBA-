# Road-Building-Agent-RBA-
This is the Road Building Agent (RBA) Repository, where all code relative to the development of my RBA will be made, tested and posted.

## Engineering baseline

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
ENG-002 used package version 0.0.2; the current milestone is described below.

## Read-only inspection bridge (ENG-003, package 0.1.0)

The current engineering milestone adds bounded inspection of two approved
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
