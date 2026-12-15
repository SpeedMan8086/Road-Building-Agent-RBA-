# ENG-009 PM corrections • Partial, independent review requested

Branch codex/eng-009-real-world-references, PR #12. CEO-2026-12-15-PM-ENG009-GOV001.
Only the two corrections are proposed. The original submission below and its
Blender measurements, binary digests and process IDs remain historical.

- Oracle and tests 49b627afee6af93ecd5893e2b6f01b0b568cb987.
  [Red baseline](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49433312299)
  reproduced missing centers and admission links on both platforms.
- Implementation including reviewed pins 5719c7e83874d25a57cbafb3f0328c389342f251.
  [GitHub Actions](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49433659523)
  ran python scripts/check.py. Linux Python 3.12.14 passed 169.
  Windows Python 3.12.10 passed 165, with four prior POSIX/Linux skips.
  The intermediate pin check rejected changed code as expected. Only eight
  changed engineering file hashes were updated after independent agreement
  between runners. See references/script_pins.json. Live doctrine unchanged.
- Final report-only head and workflow are tracked in the PR description to
  avoid a self-referential SHA. See pm_corrections in the qualification JSON
  for saved sample records, UTCs, denials and case-linked CI test receipts.
  These use synthetic approvals and temporary test authorities.

PM-01. PM reported (95,205) and (96,204) as observed. Both now return
derived −1 m from west center (100,200), which remains observed. Numeric
values and tie rules unchanged. Off-center bilinear is derived. Both blocked
examples retain null height and reasons. No road height authority.

PM-02. A single b receipt previously obscured c/e admission. Stable content
and scope hashes now match across platforms per case. Timestamped receipt
digests differ. The signed transaction, saved case receipt and reopened
object reference the exact admission. Python tests verified persisted
requests and refused malformed, substituted, stale and replayed inputs.
The new Blender path still requires actual verification.

**Gates.** A and C passed synthetic Python checks. B numerical controls and
D adapter tests passed. B/D Blender persistence and E actual recovery remain
unverified on this correction. F NOT RUN. Cloud startup failed during
executor capability negotiation. No current local shell, Blender PIDs,
candidate hashes or new recovery evidence available. Rerun all commands in
the historical reproduction section in a fresh pinned Cloud workspace,
including check_references.py, before acceptance. Do not substitute old
Blender results or Windows Python CI. No real data, new physics work or
new privileges.

Changed since PM baseline 14de99a

- references/adapters.py
- references/intake.py
- references/plans.py
- references/contracts.py
- references/store.py
- references/blender/operations.py
- references/validation.py
- scripts/check_references.py
- references/script_pins.json
- tests/test_pm009.py
- docs/engineering/REFERENCE_PACKAGES.md
- reports/ENG-009_COMPLETION_REPORT.md
- reports/ENG-009_QUALIFICATION.json

---

# ENG-009 • Reference package readiness, RBA 0.3.1

**Partial.** Synthetic adapter and Cloud visual qualification A–E completed.
**F, real-world pilot, NOT RUN.** No source-specific CEO grant or approved
payload. Official GSI documentation requests were blocked by the Cloud
proxy with CONNECT 403. Product, availability, licensing, accuracy, vertical
realization and provider XML/GML compatibility remain unverified. No
external dataset, production project or Hakone work. Only the representative
synthetic XML profile is supported. See [proposed pilot and two decisions](../docs/engineering/ENG-009_PILOT.md).

Branch codex/eng-009-real-world-references from 64c581d. Independent
[oracle](../references/fixtures/ORACLE.md)
`19488854d38fb9a7d85769ed66c0424174ac7d68` preceded implementation.
Tested Blender implementation `8c3e3a118b39fa504f10817404c283bcb36e4ef2`.
Tests `16499ba88b7a2d010954a3863c216bfeeba09e44`.
[Structured evidence](ENG-009_QUALIFICATION.json) includes trusted source
metadata, receipt timestamps, file and revision hashes, geographic tables,
per-case measurements and process identities. See [adapter limits](../docs/engineering/REFERENCE_PACKAGES.md).

## Measured outcomes

A. Separate fixed synthetic receive and processing decisions. Instrumented
tests denied bad grants and paths before opening files, distinguished
altered receipt hashes from decode errors, and rejected archive signatures,
references, unsupported metadata and unauthorized scope. Revoked and stale
approvals failed. An actual repeated execution was denied. Tests include
controlled mocks of file access and junction detection. No live provider
requests or operating-system isolation claims arise from those tests.

B. Offline PROJ 9.6.0 supplied independent geographic truth only. Runtime
uses standard-library WGS84 math. At 140°E, 35°N, h=50 m, three controls
had maximum ENU discrepancy 4.49e-16 m. Two held-out points had maximum
3.56e-15 m and RMSE 2.52e-15 m or less. This is numerical agreement.
Grid ties and checkpoints had zero residual for unit scale, +90°,
translation (200,−100) m after the (100,200) sheet offset. Inverted
registered survey XY agreed with the preexisting synthetic table within
1.94e-9 m. Maximum reopened inverse grid error 1.715e-6 m and angular
error 1.672e-11 degrees. LAB-Z is independent of ellipsoidal heights.
No Japanese datum conversion or geographical accuracy claim.

C. Ten raster expectations matched, including two blocked interpolations.
Shared column (120,200) gave 1 m, east bilinear (125,195) gave 2.5 m at
equal quarters. Grid resolution 10 m. No accuracy estimate. Separate
profile files in [eng009](eng009/) contain actual axis and edge comparisons,
tile-local cell indices, weights, masked samples, signed discrepancies
and section lineage. Terrain never supplies road camber.

D. Three actual Blender saves and independent reopenings. All supplied
registered locks identical at float32 precision. Single connected quad
strips with positive face and triangle areas, upward normals, no detected
crossings, duplicate vertices, loose or nonmanifold elements. One new
RoadWhiteLines material, RoadUV with 4 m longitudinal repeat. Widths
5.5–6.3, 6.0–6.6 and 5.4–5.9 m respectively. Left minus right Z goes
from +0.30 to −0.30 m. Maximum bank error 1.834e-5 rad and grade error
7.38e-8 or less. Reference comparison uses 257 parameters plus controls.

| Visual case | XY/Z controls | V/E/Q/T | Max boundary error m | Max width error m | Usable terrain comparisons | Worker / verifier |
| --- | --- | --- | ---: | ---: | --- | --- |
| [Irregular](eng009/irregular_boundary_overlay.svg) | 23/23 | 52/76/25/50 | .0086933 | .00095644 | [64/78](eng009/irregular_coverage.svg) | 28611 / 28625 |
| [Hairpin](eng009/hairpin_map.svg) | 17/17 | 146/217/72/144 | .0081414 | .00245745 | [202/219](eng009/hairpin_coverage.svg) | 28648 / 28669 |
| [Provisional](eng009/provisional_map.svg) | 11/10 | 22/31/10/20 | .000000116 | .000000191 | [27/33](eng009/provisional_coverage.svg) | 28687 / 28707 |

All candidates await review. Right Z at E station 15 remains a provisional
0.30 m interpolation tied to e-right-1 and e-right-3 at 10 and 20. Grade
and bank dependencies retain review state. Conflicting elevations retained
competing claims and blocked construction. Missing XY, paint and branch
mismatch blocked in numerical tests. The CSV preflight initially rejected
the historical c-right-extra ID. The bounded grammar now recognizes it.
A development launch failed on a missing single-plan import before Blender
started. The tested commit resolved the import and rechecked pins.

E. Fixed fault PID 28730 raised the separate protected nonphysics sentinel
vertex. Verifier 28747 exited 17 on that object only. The physics-named
vertical guard and shared mesh alias remained unchanged. PID 28763
independently verified recovered semantic revision equal to source.
Source, checkpoint and recovered SHA-256
`5eb18ee8ec553839df68af3664ca2e3529355dfed14f0a356cac62707b4957fc`.
All candidate digests and quarantined failure are in the summary.
Private lab artifacts/eng009/eng008-r9e8mx8e uses the inherited source
prefix. See sources/geo001.blend and transactions/{id}/checkpoint.blend,
worker/candidate.blend, verification and the recorded recovery directory.
No binary, key or private workstation information published.

## Commands and baseline

Linux Cloud x86-64 Python 3.12.14, installed Debian Blender 4.3.2+dfsg-2,
embedded Python 3.13.5, build hash/date and distribution archive unknown.
Executable SHA-256
`0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`.
Local Python 165 passed, zero failed or skipped including all 144 baseline
tests. Installed dispatcher verified doctrine. Actual baseline commands
through ENG-008 exited zero including expected negative cases. ENG-007
ran only the existing historical regression. No physics development.

```bash
P=.venv-test/bin/python
A="$PWD/artifacts/eng009"
mkdir -p "$A"
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir "$A/wheels" .
"$P" -m pip install --no-index --no-deps "$A"/wheels/*.whl
"$P" scripts/check.py
.venv-test/bin/rba --repository .
"$P" scripts/check_blender_lab.py --output-parent "$A" --blender /usr/bin/blender
config=$("$P" scripts/prepare_bridge_fixtures.py --output-parent "$A" --blender /usr/bin/blender)
"$P" scripts/check_bridge.py --host-config "$config"
for suite in mutation construction boundary products geo references; do
  "$P" "scripts/check_$suite.py" --output-parent "$A"
done
```

## GitHub verification

[Workflow 49322482143](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49322482143)
at aeef409ef8ff4b7a21206e7ec46e955e1065f4ce passed before this report
update. Linux Python 3.12.14 passed 165 with zero skips. Windows Python
3.12.10 passed 161 with four skips covering Linux worker artifact modes,
parent death, POSIX key permissions and Linux seccomp/resource controls.
No failures. These checks do not qualify Windows Blender.

## Separate release and remaining work

[Draft governance PR #11](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/pull/11)
at 524338907a7417741baa96bd4bd675953ff3e369 contains both trees, 19 proposed
replacements, hashes, migration, rollback and three offline review tests.
[Governance checks](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49320881173)
passed Linux 147 and Windows 143 with four skips. No activation. Current
v1.0.0 and 13 pins preserved. CEO physics exclusion remains binding.

No linked Windows execution target in Cloud. See [local handoff](ENG-009_LOCAL_HANDOFF.md).
Windows Blender, add-ons, exporter and simulator remain unqualified.
Synthetic keys, same-user filesystem access, journal rollback, process
supervision and power-loss risks preclude production. Next seek permitted
official documentation and rights review, then separate exact acquisition
and processing decisions. Qualify elevation alone unless independent
physical edges, heights and credible controls are supplied.

## Changed files

```
docs/engineering/ENG-009_PILOT.md
docs/engineering/REFERENCE_PACKAGES.md
docs/engineering/RTP_TOOL_REGISTRY.json
docs/engineering/RTP_TOOL_REGISTRY.md
mutation/containment.py
mutation/script_pins.json
pyproject.toml
references/__init__.py
references/adapters.py
references/blender/corrupt.py
references/blender/inspect.py
references/blender/mutate.py
references/blender/operations.py
references/contracts.py
references/fixtures/.gitattributes
references/fixtures/ORACLE.md
references/fixtures/controls.json
references/fixtures/east.xml
references/fixtures/levels.csv
references/fixtures/survey.csv
references/fixtures/west.xml
references/host.py
references/intake.py
references/plans.py
references/qualification.py
references/script_pins.json
references/spatial.py
references/store.py
references/validation.py
reports/ENG-009_COMPLETION_REPORT.md
reports/ENG-009_LOCAL_HANDOFF.md
reports/ENG-009_QUALIFICATION.json
reports/eng009/hairpin.json
reports/eng009/hairpin_boundary_overlay.svg
reports/eng009/hairpin_coverage.svg
reports/eng009/hairpin_cross_sections.svg
reports/eng009/hairpin_elevation_profiles.svg
reports/eng009/hairpin_map.svg
reports/eng009/irregular.json
reports/eng009/irregular_boundary_overlay.svg
reports/eng009/irregular_coverage.svg
reports/eng009/irregular_cross_sections.svg
reports/eng009/irregular_elevation_profiles.svg
reports/eng009/irregular_map.svg
reports/eng009/provisional.json
reports/eng009/provisional_boundary_overlay.svg
reports/eng009/provisional_coverage.svg
reports/eng009/provisional_cross_sections.svg
reports/eng009/provisional_elevation_profiles.svg
reports/eng009/provisional_map.svg
scripts/check_references.py
src/rba/__init__.py
tests/test_references.py
```
