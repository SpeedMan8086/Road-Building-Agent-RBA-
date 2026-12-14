# ENG-008 • Reference and protection contract

Only the three synthetic fixtures under geo/fixtures have grants. Version 1
manifests in geo/sources.py are trusted host definitions. A caller cannot
supply a new path, claim a grant by copying metadata or introduce a new CRS.
Operations are inspect, sample, derive and local store for the listed cases.
Public reporting is limited to the authorized synthetic engineering evidence.
No real redistribution grant exists. Acquisition date, external provider
license and accuracy are unknown or inapplicable. Disable a source through a
reviewed registry change and revoke outstanding approvals. A source change
requires review and new hashes. Runtime checks permissions before opening
the selected payload and authenticates the same bounded bytes before decoding.
The engineering code integrity check also hashes all fixed files as opaque bytes.

## Spatial domain

Local synthetic projected grid LAB-EN uses E,N,H meters, LAB-Z vertical,
90..150 E and 150..210 N. The first two control pairs establish a unit
scale rotation, the third must span area with sine at least 0.01 in
magnitude and preserve orientation. Both initial baselines must be at least
1 m. All controls and separate checkpoints must pass residual limits.
Forward p maps to b + R(p-a), inverse to a + transpose(R)(p-b), H unchanged.
The qualified solution is +90 degrees around grid (100,200) at local zero.
Blender coordinates are right-handed metric XYZ. Unsupported units, geoid
heights, rotated grids and arbitrary axis orders require separate definitions.

Separate WGS84 mathematical exercise uses longitude then latitude in degrees
within ±0.01°, ellipsoid height within ±500 m. Semi-major axis 6378137 m,
inverse flattening 298.257223563. Compute prime vertical radius and ECEF,
then ENU at (0,0,0) by Y,Z,X−a. Invert by six latitude iterations and recover
height from horizontal radius. No link to LAB-Z, Japanese CRS or operational
geographical accuracy. See [oracle](../../geo/fixtures/ORACLE.md).

## Property decisions

Survey XY establishes only physical edge locations. Levels Z establishes
only height at the same control identity, side, branch, feature and station.
Both are synthetic encodings of the same analytical fixture. No claim of
independent real acquisition. Exact supplied components are locked. The
adapter retains raw tables and exposes explicit frame and anchor IDs to
ENG-006. Missing, contradictory or duplicate claims block the strip.
The conflict record retains competing rows. Paint is ineligible. No nearest
branch search. Only the explicitly signed E hypothesis permits a missing
component. Its absent measurement stays unresolved in the raw ledger.
The derived right Z, midpoint, bank, crossfall and affected adjacent grades
carry provisional review status. Width still uses both horizontal edges.
Cubic bracketing links identify intervals, not every slope dependency.
The full tables, interpolation method, branch and revision remain bound.

The comparison grid has center origin (90,210), 7 × 7 samples every 10 m
east and south. Nearest ties go to the larger index. Bilinear uses positive
tensor weights only. Block across the known step or through null cells.
Sample at each reopened pair and analytical reference axis. Compare edge
heights for diagnostics. Unknown accuracy and coarse spacing make this
source ineligible for bank, elevation replacement or conflict resolution.
No confidence scores. Midpoint is the mean of edge XYZ, width is horizontal
lateral projection, crossfall is left minus right Z divided by width, bank
its signed arctangent. Grade uses midpoint rise over reference-axis chord.
The 4096-panel axis length differs from survey parameter and edge lengths.
The physical irregularities in B are retained as sharp controls.

## Execution and security

GeoRequest schema 5 binds a fixed catalogue plan with raw table checksums,
registration and provenance digests, evidence, branch, locks, target,
hypothesis and visual settings to geo001 source hash and semantic revision.
The synthetic engineering issuer alone signs one-use approvals with nonce,
limits and expiry in the ENG-004 journal. Code pins include the acceptance
specification. Treat issuer strings and host trust as lab assumptions.
An exact new-object allowlist and new material prevent targeting any old
object or shared mesh. The sole engineering fault moves an unrelated
protected sentinel. The physics-named triangle and alias stay untouched.
No production tools added. Unknown dependencies in other scenes have no grant.

Blender runs in bounded private stage directories with controlled environment,
factory startup, disabled autoexec, existing Linux seccomp and resource
limits, parent-death and process cleanup. Each worker stage has a 60 s
limit, 16 MiB per artifact and 96 MiB transaction budget. Independent
reopening verifies recorded properties, analytical geometry, UVs, inventory,
guard snapshots and ledger. Host recomputes the result. Compare stored
float32 values exactly with registered inputs and measure inverse error
separately. All three strips are isolated. No external seam is claimed.
Keep failed candidates quarantined. Trusted recovery uses geo.host.recover
on the verified private root, with no automatic acceptance.

Residual risks include shared UID access to keys, files and writable pins,
check/open races, rollback of the entire journal, parser risk, descendants
after host failure, polling rather than total disk quotas, and power loss.
No hostile-file protection. Require independent signing and revocation,
immutable deployment, read-only mounts, kernel quotas, supervised process
trees, external monotonic audit storage and crash testing before production.

## Future reference review

Before even a small real sample, obtain exact CEO scope and a reviewed rights
record covering provider, product, area, date, retrieval, use, derived works,
attribution, retention, deletion and transfer. Limit access to the approved
package. Hash and quarantine it. Check independent control points, date,
resolution, uncertainty and coverage separately per property before use.

| Possible source | Potential support | Independent checks and limits |
| --- | --- | --- |
| Elevation grid | Broad relief and grade | Check datum and surveyed heights. Terrain may miss deck height or camber. |
| Orthophoto | Plan edges and alignment | Check rectification, dates, occlusion and ground scale. Paint alone cannot establish asphalt. |
| Licensed vector survey | Axis or measured boundaries | Verify feature definitions, registration, revision and surveyed control residuals. |
| Ground images | Surface features and side identity | Require calibration, scale, location and separate height controls. |
| Drive-along | Sequence and visible transitions | Verify rights, time, pose and independent distances. Perspective alone cannot establish dimensions. |
| Founder measurements | Specific width, bank or anchor | Record instrument, method, component, date and independent repeat measurements. |

Photorealistic tiles do not establish LiDAR provenance. No blanket provider
ranking, scraping, external dataset acquisition or paid calls.
