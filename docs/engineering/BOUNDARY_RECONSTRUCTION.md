# ENG-006 bounded boundary reconstruction

Version 0.2.1 adds engineering-only evidence reconstruction through the accepted
ENG-004 transaction engine and ENG-005 fixed-adapter pattern. It is not an active
production RBA tool, geographical acquisition pipeline or general inverse solver.
Only seven pinned synthetic plans and the known boundary001 source are authorized.

## Evidence, coordinates and correspondence

`Observation`, `SurveyFrame` and `BoundaryRequest` are explicit contracts. Request
schema 3 binds evidence contract schema 1: meters/radians, right-handed XY, +Z up,
travel in increasing supplied survey parameter. Every observation has a stable ID,
side, station, branch, XYZ component availability, physical feature, synthetic
source, status, coordinate locks and optional supplied uncertainty. Unknown/paint
features cannot define asphalt width. Missing Z is never silently invented.

The reference frame is surveyed correspondence evidence, not the geometric road
midpoint. Supported frames are line, line-to-circular-arc, circular arc and cubic
S reference axes, optionally rotated/translated. Each boundary independently fits
its signed lateral offset and elevation versus the supplied station parameter.
Side sampling may differ in count and spacing. All control parameters are retained;
there is no index pairing or normalized boundary-length pairing. Wrong branch,
invalid ordering, unsupported frames and longitudinal skew over 1e-5 m are denied.
These contracts require externally established correspondence; they do not infer
unknown station identities from arbitrary XY point clouds. Multiple possible
hairpin matches without an authoritative branch/station remain unresolved.

For tangent T, left lateral N and difference D=L-R, transverse width is D.xy dot N;
skew is D.xy dot T; plan separation is |D.xy|; 3D length is |D|; elevation difference
is D.z; bank is atan2(D.z, transverse width), positive left high. Left/right offsets
and midpoint displacement are independent values. The S parameter is longitudinal
X in its local analytic survey frame, not chainage. Reported plan length uses a
4096-panel reference-axis XY polyline and labels this numerical approximation.

## Fitting and authentic irregularities

`BoundaryFit` supports piecewise linear and scalar shape-preserving cubic Hermite
interpolation, reusing the qualified ENG-005 primitive. Endpoint extrapolation is
rejected. Sharp controls force adjacent intervals linear. Offset and Z channels
are separate; no output smoothing removes specified bumps, depressions or grade
breaks. Scalar shape preservation does not prove arbitrary spatial nonintersection;
quad/edge topology is validated separately and invalid offsets are rejected.

`asymmetric` preserves the left endpoint and independently adjusts the right by
an authorized width, fixed-Z or fixed-crossfall mode. Qualification uses +0.4 m
right expansion. Its input plan explicitly marks right XY adjustable (and Z only
for fixed-crossfall); left anchors remain locked. Raw observation differences are
reported separately from fitting residuals after that authorized change. Locked
components cannot be silently overridden. The measured reference axis is never
forced to become the midpoint.

`constrain` updates XY with Z locked, or Z with XY locked, protecting designated
source indices. Actual Axis_H and Axis_V fixtures start with different intentionally
incorrect interior components, and the verifier checks both the result and exact
unchanged locked source components. `elevation_constraint` accepts supplied center
Z and bank, checks locked endpoints and rejects contradictions. Independent left/
right fitting preserves varying signed bank and intentional elevation features;
center/camber checks are explicitly supplied in the irregular-S plan.

## Provisional and unresolved evidence

Only a bounded Z gap of at most 10 parameter units, with verified locked anchors
at both ends and explicit linear-hypothesis authority, is supported provisionally.
The current fixed case omits right Z at station 15 between stations 10 and 20.
Known interior Z conflicting with the declared missing interval, unbounded gaps,
unknown XY, absent supporting anchors or missing gap authority are blocked.
No confidence percentage or numerical uncertainty bound is fabricated. Alternatives
requiring new measurements remain future review actions, not generated evidence.

The saved Evidence_Record contains JSON scalar metadata: exact evidence digest,
plan, observed IDs, station IDs/parameters, source links, gap, derived/provisional
status and review-required flags. The verifier independently checks these fields
after reopening. Input verified anchors remain traceable; unobserved interpolation
is labeled derived, never upgraded to verified. Provisional candidates remain
provisional in their persisted ledger, validation and report even though the host
transaction is awaiting_review. Neither state implies accepted construction.

## Protected continuation

The approved source approach is rotated pi/6 and translated (15,-8,2). Continuation
uses its existing terminal pair as a shared edge. Original four vertices, first
face and stored source properties remain unchanged. A discrepancy over 1e-5 m
blocks the connection; no source snapping is permitted. Saved source components
are retained bit-for-bit even when the analytically computed new seam differs by
float32 roundoff. The independent validator checks seam equality and reference
alignment. Attributed mesh append remains deferred; the sentinel's existing UV,
material, modifier, transform and custom properties remain protected.

## Sampling, measurement and limitations

Adaptive refinement tests each side at quarter/mid/three-quarter points against
linear chords: target 0.01 m, maximum spacing 4 parameter units, section changes
<=0.2 m width/elevation and 0.03 rad bank. Mandatory controls are retained, maximum
256 quads and depth18. This is a bounded numerical method, not a continuous proof.
The separate precommitted oracle uses analytic references and tests 257 uniform
reference stations plus all input controls. Held-out boundary/width tolerances are
0.04 m, bank 0.001 rad, and known-component/anchor/elevation 1e-5 m. Protected stored
components are exact. These are synthetic tolerances, not real-world accuracy.

Reports distinguish raw observation changes, fitting residuals, held-out reference
3D deviations, signed lateral/vertical errors and closest-segment distances.
Max/mean/RMSE/nearest-rank p95, anchor/width/bank/seam errors, missing/unmatched counts,
observed-component coverage and reference coverage are explicit. A closest distance
alone does not validate correspondence. An independent analytic uniform reference
baseline uses <=0.5 parameter units plus mandatory controls; it is a numerical
comparison, not an additional Blender candidate or identical computational workload.

Actual mesh wireframes, reference overlays, elevation profiles and entry/middle/
exit cross-sectional profiles are generated from independently reopened vertices.
Provisional profile stations are marked amber. No conceptual illustration substitutes
for Blender execution. Current topology is a single quad across each section; full
crowned pavement or multiple transverse camber segments are deferred.

## Authorization, security and commands

Approval binds source fixture/hash/semantic revision, exact evidence bytes and
parameters, tool version, permitted creation/append/axis scope, uncertainty policy,
limits, expiry and one-use budget. Trusted synthetic issuance remains separate from
requests. The same signed store/checkpoint/independent-verifier/recovery state engine
is used, not a second unprotected mutation path. Failed candidates are quarantined;
recovery creates another copy and independently verifies byte and semantic equality.

Linux seccomp, process cleanup, resource/time/output/storage bounds and parent-death
handling are retained. Workers now set umask077; a real contained process test
checks mode0600 under an initially permissive umask. This is defense in depth,
not a new user boundary. Cloud namespace/uid-map restrictions and unavailable
Landlock remain; no bypass or new network access was attempted. Same-user key/file
access, races, signed-journal rollback, descendant supervision and power-loss/disk
quota limits remain unresolved. No production authentication or hostile-file safety
is claimed. No paid calls, external geography or third-party add-ons are used.

```sh
python scripts/check.py
python scripts/boundary_lab.py prepare --output-parent /absolute/approved/artifacts
python scripts/boundary_lab.py --help
python scripts/check_boundary.py --output-parent /absolute/approved/artifacts
```

Use separate `issue`, `execute`, and `recover` CLI operations as in ENG-005. The
qualification script acts as trusted synthetic issuer, labels pure-Python preflight
denials separately, and runs actual Blender negative/recovery. Keep keys and binary
artifacts local. Windows requires a separately reviewed profile; Python CI alone
is not Blender qualification. The production dispatcher remains read-only.
