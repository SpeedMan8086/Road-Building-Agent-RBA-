# ENG-002 completion report — Blender Engineering Laboratory

Status: Cloud synthetic integration qualified for management review; Windows
Blender qualification remains pending. This submission is not CEO acceptance,
production deployment or authorization to construct Hakone Turnpike.

Directive: `engineering/ENG-002.md`. Base: `cc8cc9f` (published directive following
accepted ENG-001 merge `47f62e88f369bc1bac2996bb3878fbaa7fb2915a`).
Branch: `codex/eng-002-blender-lab`.
Implementation SHA: **`e43fda6e0498c68da1ca3d4888c9f0a30e20d9c5`**.
The report is committed separately to identify the exact tested implementation.

## Delivered scope and preservation

Added fixed engineering-only probe/create/verify scripts, pinned synthetic fixture
with explicit expected coordinates/indices, subprocess orchestration, structured
result validation, actual wireframe evidence, unit and real integration checks,
provenance manifest and Linux/Windows instructions. Package version is 0.0.2.
No new production tool is registered; the wheel still contains only the read-only
RBA package. The lab has no arbitrary script, code, shell or .blend input API.

All thirteen hash-pinned documents match their existing SHA-256 values. North Star
v1.0.0, doctrine pins/loader, production CLI/dispatcher and original 15 tests remain
unchanged. ENG-002 supersedes the AGENTS scheduling pointer only. Existing branches
and accepted files were preserved. No production projects, geographic references,
external assets, paid APIs, credentials or expanded network permissions were used.

## Environment, versions and provenance

| Item | Actual observation |
| --- | --- |
| OS / architecture | Debian GNU/Linux 13.7 (trixie), Linux 6.18.64, x86_64 |
| Harness Python | CPython 3.12.14 |
| Build backend | setuptools 84.2.1, already provisioned |
| Installed RBA package | rtp-rba 0.0.2, offline wheel build/install |
| Blender | 4.3.2, `/usr/bin/blender` |
| Package ownership | `dpkg-query`: blender 4.3.2+dfsg-2, amd64 |
| Executable SHA-256 | `0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4` |
| Blender embedded Python | 3.13.5, `/usr/bin/python3.13` |
| Blender build hash/date/time | All reported `Unknown` |
| Auto-execution | Disabled in the actual Blender probe |

Installation provenance is a **preinstalled Debian Cloud lab candidate**, not a
verified official Blender download. No installation was performed. Original
transaction, archive URL/checksum and upstream build identity are unavailable.
Executable hashing does not attest shared libraries/system packages. These gaps
are retained in `lab/manifest.json`; no checksum or build identity was invented.

## Exact commands and results

Run from `/workspace/Road-Building-Agent-RBA-`, except the initial version probe
whose working directory was `/tmp`:

| Command | Result |
| --- | --- |
| `.venv-test/bin/python scripts/check.py` before changes | Original 15 tests passed, zero skips |
| `command -v blender` / `readlink -f /usr/bin/blender` | `/usr/bin/blender` |
| `blender --version` | Blender 4.3.2 |
| `sha256sum /usr/bin/blender` | Matches executable pin above |
| `dpkg-query -S /usr/bin/blender` | Owned by blender package |
| `dpkg-query -W -f='${Package} ${Version} ${Architecture}\n' blender` | blender 4.3.2+dfsg-2 amd64 |
| `uname -srm` / `cat /etc/os-release` | OS/architecture recorded above |
| `blender --background --factory-startup --disable-autoexec --python-exit-code 17 --python /workspace/Road-Building-Agent-RBA-/lab/blender/probe.py` | Exit 0; real Blender/embedded Python metadata |
| `python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .` | Built rtp-rba 0.0.2 offline |
| `.venv-test/bin/python -m pip install --no-index --no-deps --find-links dist rtp-rba==0.0.2` | Installed 0.0.2 without network/runtime dependencies |
| `.venv-test/bin/python scripts/check.py` | 31 tests passed in 0.734 s; zero failures/skips |
| `.venv-test/bin/python scripts/run_blender_lab.py --blender /usr/bin/blender` | Actual creation/save/reopen/verification passed |
| `.venv-test/bin/python scripts/run_blender_lab.py --blender /usr/bin/blender --negative-test` | Expected CLI exit 1; actual verifier exit 17; coordinate failure |
| `.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender` | Positive/negative integration qualification passed |
| `mkdir -p artifacts/eng002` | Created ignored artifact parent |
| `.venv-test/bin/python scripts/check_blender_lab.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng002` | Final committed implementation passed; evidence retained below |
| `.venv-test/bin/python -m compileall -q lab scripts tests` | Passed; syntax check, not lint |
| `.venv-test/bin/python -m pip check` | No broken requirements |
| `git diff --check` / `git diff --cached --check` | Passed |

Pip printed a harmless unwritable-cache warning; it disabled its cache and
completed offline. No linter is configured. No failed nominal Blender run occurred.
The intentional corrupt-geometry result is an expected negative test, not a
construction retry. Earlier exploratory synthetic workspaces remain under `/tmp`;
the canonical final evidence below comes from the committed implementation.

## Actual Blender integration and measurements

Positive workspace:
`/workspace/Road-Building-Agent-RBA-/artifacts/eng002/rba-eng002-o0sjwngn`

Creation PID **1926**, independent verification PID **1937**. Probe/create/verify
exit codes **0 / 0 / 0**. Each process ran headlessly with factory startup,
auto-execution disabled, fixed scripts, no shell, a controlled working directory
and sanitized environment, a single thread and a 60-second timeout. Exact argument
arrays, stdout/stderr and exit codes are preserved in `*.process.json`/`*.txt`.
The verifier opened the actual saved `.blend` and did not read the creation log.

| Measurement | Actual | Required |
| --- | ---: | ---: |
| Vertices | 22 | 22 |
| Edges | 31 | 31 |
| Quads | 10 | 10 |
| Loop triangles | 20 | 20 |
| Boundary / interior edges | 22 / 9 | 22 / 9 |
| Connected components | 1 | 1 |
| Loose vertices / edges | 0 / 0 | 0 / 0 |
| Maximum Euclidean coordinate error | 3.8146972691777137e-7 m | <= 1e-5 m |
| Face normal Z range | 0.9934089779853821–0.9997942447662354 | All upward |
| Face area range | 29.02336311340332–32.90922546386719 m² | All positive |

All explicit face indices/winding and edge incidence passed. All 20 triangle areas
were positive and their normals upward. One object `RBA_LAB_Road_001`, identity
transform, meters/scale 1, no modifiers/constraints, exact artifact path and
unchanged file hash passed. This 1e-5 m tolerance is synthetic numerical precision,
not a real-world road accuracy standard. Span is transverse Y span.

## Artifacts and visual evidence

Files below are local in the positive workspace, **not committed or uploaded**:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| road001.blend | 451960 | `d34b419df0450769417e352e86e711e78edcd3507318aa414b15ff04b766ef06` |
| verify.json | 9483 | `780e0766581862ac60bb0489edd8c351289b7dd30f06e9feb204656585c635fa` |
| top.png | 6657 | `b02e10eab03133530c77a0178b28154eafaa4141c96720f5b1a0839ce9d2d16a` |
| perspective.png | 5567 | `fc6d44b9199e4576129ea2fce22e71d53d5b920f3ecd0361c91dd8dc2f701333` |
| top.svg | 2684 | `6554c5a6a45c2b56c04c6109bbfeb12c410ea24e3e5027e1e18f749f08723780` |
| perspective.svg | 2694 | `d612fcfee12e4c88b792a61f1be073e7b83826390d098f6b3cd93acf18bf2a6e` |

Images are top/perspective wireframe projections of the **actual reopened** mesh,
not illustrative substitutes, shaded Blender renders or screenshots. PNGs and
labelled SVGs represent the same geometry. Structured JSON contains all measured
coordinates, face/triangle normals/areas and edge incidence. `run.json` hashes the
fixture, scripts and all generated outputs; `qualification.json` links both runs.
Retain/copy evidence to authorized storage before Cloud expires; GitHub source
alone does not contain the binaries. No simulator or shading result is claimed.

## Failure qualification

Negative workspace:
`/workspace/Road-Building-Agent-RBA-/artifacts/eng002/rba-eng002-k99t4uf2`

Actual Blender created a new isolated synthetic road with vertex L0 shifted +0.01 m
in Z. Creation PID 1959; independent verification PID 1971. Probe/create/verify
exit codes **0 / 0 / 17**. The verifier measured error **0.00999999977693733 m**,
failed only `coordinates`, wrote failed JSON and raised an exception. No false
success. Negative `.blend` size 451960 bytes; SHA-256
`8552c501cb969be7d4f1da7afa19fd6362ffe7dc8daaf4c9d0d44f5a140a350b`.

Additional unit tests cover invalid/non-finite fixture data, fixture hash mismatch,
missing/wrong executable and unpinned platform, wrong/malformed version probe,
missing/malformed/duplicate/non-finite JSON, contradictory success results,
existing output preservation, traversal/alternate stream rejection, linked paths,
environment isolation and timeout/crash results. Timeout/crash checks use labeled
controlled subprocess doubles; they are not claimed as actual Blender failures.
The original 15 ENG-001 tests are preserved and included in the total of 31.

## CI and platform limitations

[PR #4](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/4) is open for
Project Management review. [CI run 49220933886](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49220933886)
completed successfully on revision `23a3e74154a345488cfd36d04cce794a81e55ac7`.
Job steps and actual logs were inspected:

| Hosted platform | Actual result |
| --- | --- |
| Linux / Python 3.12.14 | 31 tests passed in 0.605 s; zero skips; installed CLI passed |
| Windows / Python 3.12.10 | 31 tests passed in 0.823 s; zero skips; installed CLI passed |
| Windows Blender inventory | `candidates: []`, `integration_status: NOT RUN` |

All three symlink tests ran successfully on both hosted platforms. Windows
inventory searched PATH and the usual Program Files Blender directory and found
no candidate; no Windows Blender process was run. The CEO's workstation was not
available. Actual Windows headless qualification is **pending**, not a passed or
silently skipped test. The smallest next step is an authorized Windows lab
installation with reviewed version, provenance/checksum and manifest pin, then
the documented integration command. No installation/network changes were made.

Blender integration is explicitly run/evidenced in Cloud, not pretended by Python
CI. A gated hosted Blender integration job was deferred because no verified
distribution is provisioned there; no unapproved download was introduced. This
report-only update leaves tested runtime/lab/CI code unchanged; the PR checks
also record the subsequent run for the final report revision.

## Changed files and next directive

Implementation: `.gitattributes`, `.github/workflows/python-checks.yml`, `README.md`,
`docs/engineering/BLENDER_LAB.md`, `docs/engineering/DEVELOPMENT.md`,
`lab/__init__.py`, `lab/blender/create_road.py`, `lab/blender/probe.py`,
`lab/blender/verify_road.py`, `lab/contracts.py`, `lab/fixtures/road001.json`,
`lab/manifest.json`, `lab/runner.py`, `lab/visuals.py`, `pyproject.toml`,
`scripts/blender_inventory.py`, `scripts/check_blender_lab.py`,
`scripts/run_blender_lab.py`, `src/rba/__init__.py`, `tests/test_lab.py`.
Report: `reports/ENG-002_COMPLETION_REPORT.md`.
Implementation diff: 20 files, 1275 additions, 2 deletions.

Remaining limits: preinstalled binary provenance gaps, no official distribution
attestation, no Windows Blender/workstation qualification, no hostile-file or OS
sandbox guarantee, preflight check/use races, no descendant process containment,
memory/output quotas or comprehensive Windows reparse-point qualification.
No authenticated production approval, checkpoint/rollback/recovery or real-project
write API exists. These limitations are not waived by successful synthetic tests.

Recommend ENG-003 focus on bounded read-only inspection of authorized copies,
typed protected-bridge contracts, stronger process/filesystem isolation, evidence
handoff and Windows binary/workstation qualification. Keep real-project writes
blocked until relevant safeguards and CEO scope are qualified. No production RTP
project or Hakone construction was accessed; no self-merge or deployment occurred.
