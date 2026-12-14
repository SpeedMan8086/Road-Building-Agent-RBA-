# ENG-001 engineering completion report

Status: submitted for Project Management review; not CEO acceptance or deployment.
Assignment: `engineering/ENG-001.md`. Engineering date: 2026-12-14.
Branch: `codex/eng-001-foundation`, based on main `d5ee757` (foundation PR #2).
Implementation commit: `423e7bba319264dfea5efb85f4f7a16dd4066a95`.
This report is committed separately so that the implementation SHA is exact.

## Scope and delivered work

Read AGENTS, North Star v1.0.0, roadmap, constitution, manager authority,
operating doctrine, quality standards, architecture, CEO ratification,
construction baseline, ENG-001, Hakone project intent and knowledge-base policy.
All 13 remain byte-for-byte unchanged from main; their digests are pinned in the
harness. No protected assets or production files were introduced or changed.

- Installed `src/rba` package with Python 3.12 compatibility, CPython 3.12.14
  validation pin, setuptools 84.2.1 build pin, and no runtime/test dependencies.
- Read-only doctrine loader checks all 13 fixed paths/digests before dispatch,
  checks North Star version, rejects absent/invalid content and linked paths,
  and returns immutable snapshots. Every request reloads doctrine.
- Typed fixed `doctrine.summary` tool and CLI; unknown/untyped requests and all
  mutation requests are denied. No arbitrary code, shell, bpy, network or model
  execution interface, and no self-approval mechanism.
- Synthetic fixtures, 15 unittest tests, empty-suite guard, Linux/Windows CI,
  offline install instructions, architecture decisions and ENG-002/003 plan.
- Ignore rules for common credentials, generated artifacts, state and assets;
  these are not a substitute for secret review or OS permissions.

## Smoke branch assessment

Inspected and preserved `codex/python-workflow-smoke` at
`457ee34f6b4b6b517e7ef52e907ce76219ecacbd`. Reused the UTF-8 temporary-file test
unchanged and adapted its Linux/Windows matrix and minimal ignore rules. Replaced
the old workflow with installed-package checks, exact versions, pinned action
commits and a timeout. Its old README assumptions were superseded by dedicated
ENG-001 documentation. No merge, rewrite or deletion of that branch or PR #1.

## Actual local evidence

Environment: existing RBA Cloud checkout, Linux, Python 3.12.14. Git fetch from
the existing HTTPS origin succeeded. Network allowlist remained restricted to
the existing GitHub hosts; no credentials added or packages downloaded in Cloud.
Blender version probe returned 4.3.2; no Blender integration test was performed.

Commands executed from repository root:

| Command/check | Actual result |
| --- | --- |
| `python --version` | Python 3.12.14 |
| `python -c "import setuptools; print(setuptools.__version__)"` | 84.2.1 |
| `python -m venv --system-site-packages .venv` | Created initial build/test environment |
| `.venv/bin/python -m pip install --no-index --no-deps --no-build-isolation .` | Built and installed rtp-rba 0.0.1 without network |
| `.venv/bin/python scripts/check.py` | 15 tests passed; 0 failures, 0 skips |
| `python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .` | Built wheel successfully using provisioned backend |
| `python -m venv .venv-test` | Created clean runtime venv without system site packages |
| `.venv-test/bin/python -m pip install --no-index --no-deps --find-links dist rtp-rba==0.0.1` | Installed built wheel offline |
| `.venv-test/bin/python scripts/check.py` | 15 tests passed in 0.737 s; 0 failures, 0 skips |
| `.venv-test/bin/python -m pip list` | Only pip 25.0.1 and rtp-rba 0.0.1 |
| `.venv-test/bin/rba --repository .` | Exit 0; version 1.0.0, 13 hashes, mutation disabled |
| `.venv-test/bin/python -m compileall -q src tests scripts` | Exit 0; syntax compilation passed (not lint) |
| `.venv-test/bin/python -m pip check` | No broken requirements |
| `git diff --check` and `git diff --cached --check` | Passed |
| Byte comparison of every pinned path against `git show origin/main:<path>` | All 13 unchanged; SHA-256 pins match |
| `git rev-parse codex/python-workflow-smoke` | Original 457ee34 commit preserved |
| `blender --version` | 4.3.2; version probe only |

Tests cover every missing/modified governing document, empty/non-UTF-8/wrong-version
North Star, invalid roots, directories in place of files, symlink files and parent
directories, repeated integrity checks after tampering, immutable doctrine,
read-only file preservation, typed/unknown/write denials and installed CLI success
and exit-2 failure cases. CLI subprocesses run outside the checkout. No mocks of
Blender are used or counted as evidence.

No failed tests occurred locally. Pip emitted a non-fatal unwritable-cache warning
and disabled its cache; builds/installations still succeeded without network.
No linter/type checker is configured, so neither is claimed as run.

## GitHub review and CI evidence

[PR #3](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/3) is open
against main for Project Management review.

Initial run [49213340178](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49213340178)
on `682f8136e4f744d8568dc8a0a910ad6eff880cdb`: Linux passed all 15 tests with no
skips; Windows failed during setup-python, before package installation or tests:
`The version '3.12.14' with architecture 'x64' was not found for Windows 2025.`

Diagnosis: the live `actions/python-versions` manifest has no Windows 3.12.14
artifact and does have Windows x64 3.12.10. Corrective change pins Windows CI to
3.12.10 while retaining Cloud/Linux 3.12.14 and Python 3.12 package compatibility.
The earlier Actions also reported Node 20 deprecation; updated to verified v6
commit pins and disabled checkout credential persistence. No permission or
network changes were needed.

Corrective commit: `843011b71e6b4ce5f25714fdd962cb8c738a4bce`.
Follow-up run [49213739563](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49213739563)
completed **successfully** for that revision. Job steps and logs were inspected:

| Platform | Actual evidence |
| --- | --- |
| Linux / CPython 3.12.14 | Install passed; 15 tests in 0.476 s, all passed, zero skips; CLI passed |
| Windows / CPython 3.12.10 | Install passed; 15 tests in 0.970 s, all passed, zero skips; CLI passed |

Both symlink tests ran successfully on both hosted runners. This report-only
evidence update does not change runtime code, tests or CI configuration. The PR
checks show the subsequent run for the final report commit; the exact verified
implementation/CI revision and logs above remain the evidence recorded here.

## Changed files

Implementation: `.gitattributes`, `.github/workflows/python-checks.yml`,
`.gitignore`, `.python-version`, `README.md`, `pyproject.toml`,
`docs/engineering/DEVELOPMENT.md`, `docs/engineering/ENG-001_DECISIONS.md`,
`fixtures/README.md`, `fixtures/denied_tool_requests.json`, `scripts/check.py`,
`src/rba/__init__.py`, `src/rba/__main__.py`, `src/rba/_doctrine_pins.py`,
`src/rba/cli.py`, `src/rba/doctrine.py`, `src/rba/tools.py`,
`tests/test_foundation.py`, `tests/test_smoke.py`.
Reporting: `reports/ENG-001_COMPLETION_REPORT.md`.
Initial implementation diff: 19 files, 711 added lines; the report and documented
CI/platform correction are additional commits. No runtime source changes were
needed for the platform correction.

## Gaps, limitations and next directive

This is a read-only engineering foundation, not a complete runtime policy system.
Trust depends on protected harness code and filesystem. No authenticated CEO
approval service, persistent state/attempt counters, audit ledger, budgets,
checkpoint/rollback, crash recovery, race-resistant isolation or full Windows
reparse-point qualification exists. No model integration, geometry construction,
production Blender bridge, simulator export or actual Windows workstation test
is claimed. CI evidence is distinct from production workstation qualification.
Repository protection/visibility settings were not changed or certified.

Recommend management issue ENG-002 for the pinned synthetic headless lab, followed
by ENG-003 for the protected bridge, after reviewing this submission. The detailed
plan uses observed Blender 4.3.2 as a candidate pending actual Windows project
compatibility; artifact hashes and embedded Python versions must be verified
before installation, not guessed. See the architecture decisions document.

Lower Hakone Turnpike remains the first eventual operational target. No exact
endpoints, reference rights, budget, geometry standards beyond ratified doctrine,
or construction authorization were inferred. No real-world construction, paid
API calls, self-merge or deployment occurred. Request Project Management review;
CEO retains acceptance and deployment authority.
