# ENG-008 • Geospatial intelligence and reference processing

Submitted for management review within the bounded synthetic Cloud scope.
RBA 0.3.0, branch codex/eng-008-geospatial-intelligence from main 7045833.
[Independent specification](../geo/fixtures/ORACLE.md) committed first as
`b9eec89da0f6638e55adc5946001e03914c0240a`. Tested implementation
`4ed2c06e429136742b3634bf4c0ed80e3ebd3b30`. New regression tests committed
as `6a7419bedb6aa7304081cdd7e509f1a9d161aac6`. No deployment or acceptance.

## Results

[Structured evidence](ENG-008_QUALIFICATION.json) includes raw payload hashes,
rights, control residuals, denials, candidate and checkpoint hashes, process
IDs, transaction identities, recovery revisions and plot hashes. Each
[case file](eng008/) includes station links, component status and raster
samples with weights. All distances are synthetic meters.

- A. Three supplied control pairs and two held-out pairs gave zero forward
  and inverse residuals at +90°, scale one, translation (200,-100).
  Equatorial WGS84 checkpoint error 4.20e-12 m or less, inverse recovered
  the input. Independent math only. Actual reopened survey roundtrip
  maximum 1.715e-6 m. No general GIS accuracy claim.
- B. All eight raster expectations matched exactly including two blocked
  bilinear requests. At (95,205) nearest gave −1 m and four equal weights
  gave −2.5 m. The grid supplies comparison only. Missing data and a
  specified grade transition never produced an interpolated height.
- C–E. Actual saved/reopened isolated RoadWhiteLines strips with RoadUV.
  Both measured boundaries retained all supplied components exactly at
  float32 precision. One connected component per strip, shared interior
  edges, clean strip counts, upward faces and triangles, no detected
  crossings, duplicates, loose or nonmanifold elements. Each measurement
  includes 257 reference parameters plus all observations. The grid column
  counts valid comparisons across the axis and both edges, independent
  of verified XY and Z control counts.

| Reopened strip | XY/Z controls | Axis length | Vertices/edges/quads/triangles | Max edge error L/R | Max width error | Max bank error rad | Grade range | Grid |
| --- | --- | ---: | --- | --- | ---: | ---: | --- | --- |
| [Irregular bend](eng008/irregular_boundary_overlay.svg) | 23/23 | 40.9441 | 52/76/25/50 | .008481/.008693 | .0009564 | 8.00e-6 | −.05319 to .09240 | 64/78 |
| [Hairpin](eng008/hairpin_map.svg) | 17/17 | 56.5487 | 146/217/72/144 | .005754/.008141 | .0024574 | 1.83e-5 | .020001 to .020003 | 202/219 |
| [Provisional](eng008/provisional_map.svg) | 11/10 | 30 | 22/31/10/20 | 1.15e-7/1.05e-7 | 1.91e-7 | 5.63e-9 | .02000 | 27/33 |

Signed left-minus-right height changes from +0.30 to −0.30 m. Entry/exit
widths were 5.5/6.3, 6/6.6 and 5.4/5.9 m respectively. Maximum absolute
grade error below 7.38e-8. [Sharp features](eng008/irregular_elevation_profiles.svg)
and [bank changes](eng008/hairpin_cross_sections.svg) survived. All await
review. E right Z at 15 is a 0.30 m linear hypothesis between e-right-1
and e-right-3 at 10 and 20. It remains provisional after reopening.
Conflicting locked elevations and side claims retained their competing
records and blocked construction in numerical tests. Also denied branch,
paint, missing XY, unbounded Z, unknown grants, redistribution and wrong
vertical reference. Unit tests exercise pre-open denial with controlled
instrumentation, altered bytes, mirror, scale, expiry, stale/revoked
authority and protected targets. Actual replay was denied.

F. Protected nonphysics sentinel corruption was independently rejected
(exit 17). Worker 23913, verifier 23957. The physics-named vertical guard
and shared alias were unchanged. Recovery independently reopened with equal
semantic revision. Source, checkpoint and recovered SHA-256 all equal
`a4085a4049c448f520a510e57d457862b7c424d6daa43049a721c4c752a02bf4`.
Private root artifacts/eng008/eng008-botelora contains sources/geo001.blend,
transactions/{id}/checkpoint.blend, worker/candidate.blend and verification
under each transaction, plus the failed transaction's recovery directory.
The failed candidate remains quarantined. No Blender binaries, keys or
private paths committed.

An initial relative output path failed before launch. An earlier trial
independently passed geometry but host comparison rejected tuple vs JSON
list representation in grid samples. Recovery succeeded. Normalizing at
the sampler fixed the discrepancy without changing acceptance limits.
Trial evidence retained separately in eng008-z5g8kat2.

## Reproduction

Linux x86-64 Cloud, Python 3.12.14. Installed Debian Blender
4.3.2+dfsg-2, embedded Python 3.13.5. Build date, build hash and original
installer archive unknown. Executable SHA-256
`0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4`.
Existing virtual environment and offline wheel build. No new dependencies.
The commands below use the repository root and a fresh artifact parent.

```bash
P=.venv-test/bin/python
A="$PWD/artifacts/eng008"
mkdir -p "$A"
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir "$A/wheels" .
"$P" -m pip install --no-index --no-deps "$A"/wheels/*.whl
"$P" scripts/check.py
.venv-test/bin/rba --repository .
"$P" scripts/check_blender_lab.py --output-parent "$A" --blender /usr/bin/blender
config=$("$P" scripts/prepare_bridge_fixtures.py --output-parent "$A" --blender /usr/bin/blender)
"$P" scripts/check_bridge.py --host-config "$config"
for suite in mutation construction boundary products geo; do
  "$P" "scripts/check_$suite.py" --output-parent "$A"
done
```

Local Python 144 passed, 0 failed, 0 skipped including all 127 prior
tests. Installed dispatcher verified doctrine. Actual ENG-002 construction,
ENG-003 inspection, ENG-004 recovery, ENG-005 construction, ENG-006
boundaries and historical ENG-007 fixed regression commands all exited
zero, including expected negative outcomes. ENG-007 physics findings
remain historical and unqualified. No corrective experiments or new
physics tool. Actual Blender runs are separate from Python CI.

## GitHub checks

[PR #10 workflow 49317244228](https://github.com/SpeedMan8086/Road-Building-Agent-RBA-/actions/runs/49317244228)
succeeded at `0123e6d7b83d33dc372f49d96c0063084c926906` before this CI
record. Linux 3.12.14 passed 144 with zero skips. Windows 3.12.10
passed 140, skipped four and failed none. The platform exclusions cover
worker artifact permissions, parent-death guard, POSIX key modes and Linux
seccomp/resource controls. Windows Python checks do not qualify Blender.

## Limitations and next decision

See [technical limits and security](../docs/engineering/GEO_REFERENCE.md),
[Windows handoff](ENG-008_LOCAL_HANDOFF.md) and the [separate proposal](../docs/engineering/ENG-008_DOCTRINE_PROPOSAL.md).
Thirteen pinned documents unchanged. Article XXIV and related language
conflict with the binding CEO exclusion. No runtime doctrine migration.
This guard protects only fixed laboratory scenes. Same-user secrets,
filesystem races, journal rollback, descendant containment and power-loss
durability preclude production. No Windows endpoint, Blender qualification,
founder add-on inventory, export or simulator tests. No real sources or
Hakone work. Recommend separate rights review and registration of a small
approved reference package before broader interpretation or planning.

## Changed files

```
docs/engineering/ENG-008_DOCTRINE_PROPOSAL.md
docs/engineering/GEO_REFERENCE.md
docs/engineering/RTP_TOOL_REGISTRY.json
docs/engineering/RTP_TOOL_REGISTRY.md
geo/__init__.py
geo/blender/corrupt.py
geo/blender/inspect.py
geo/blender/mutate.py
geo/blender/operations.py
geo/blender/source.py
geo/contracts.py
geo/fixtures/ORACLE.md
geo/fixtures/levels.json
geo/fixtures/raster.json
geo/fixtures/survey.json
geo/host.py
geo/plans.py
geo/qualification.py
geo/script_pins.json
geo/sources.py
geo/spatial.py
geo/store.py
geo/validation.py
mutation/containment.py
mutation/script_pins.json
pyproject.toml
reports/ENG-008_COMPLETION_REPORT.md
reports/ENG-008_LOCAL_HANDOFF.md
reports/ENG-008_QUALIFICATION.json
reports/eng008/hairpin.json
reports/eng008/hairpin_boundary_overlay.svg
reports/eng008/hairpin_cross_sections.svg
reports/eng008/hairpin_elevation_profiles.svg
reports/eng008/hairpin_map.svg
reports/eng008/irregular.json
reports/eng008/irregular_boundary_overlay.svg
reports/eng008/irregular_cross_sections.svg
reports/eng008/irregular_elevation_profiles.svg
reports/eng008/irregular_map.svg
reports/eng008/provisional.json
reports/eng008/provisional_boundary_overlay.svg
reports/eng008/provisional_cross_sections.svg
reports/eng008/provisional_elevation_profiles.svg
reports/eng008/provisional_map.svg
scripts/check_geo.py
src/rba/__init__.py
tests/test_geo.py
```
