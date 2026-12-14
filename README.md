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
Package version is now 0.0.2; use that version in the lab installation commands.
