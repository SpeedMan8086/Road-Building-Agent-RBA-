# Reference packages • Engineering 0.3.1

The production dispatcher remains read-only. No network client or
caller-controlled paths. Real sources disabled. See [pilot](ENG-009_PILOT.md).

## Two gates

Only the trusted host constructs Intake with a reviewed root and typed
Source and Grant records. LAB binds synthetic-009 version r1 to two CSV
tables and two XML tiles. Four 16 KiB limits, aggregate 64 KiB. The
registry and fixed qualification files are code-pinned. The intake object
is not exposed as an agent tool. All three cases are in the same granted
package, including raw tables. Each case receives its own construction plan.

Receive selects only a permitted basename and checks acquisition rights.
Reject links, junctions, traversal, streams, nonregular files, binary and
oversize input. No decompression. Quarantine is an immutable bytes receipt
in memory including UTC, case and digest. Source fixtures remain on disk.
Admission checks both grants again and hashes the same bytes before parsing.
Batch preflights all rights and budgets before opening data. Code integrity
also reads fixed fixtures as opaque bytes independently of intake. The log
records local fixture receipt time, not survey acquisition time. The trusted
fixture grants expire at 2030-01-01 UTC. Replace revoked grants through
trusted configuration and invalidate outstanding transaction approvals.
This is a synthetic authority simulation. Receipt metadata is not a
cryptographic assertion from a real provider.

## Formats and transformations

SyntheticDEM is a representative ASCII XML subset. No claim of GSI or
GML compatibility. Reject declarations, DTDs, entity syntax, URLs, alternate
encodings, excess tags, unknown fields, dimensions above 64 and nonfinite
values. Profile requires two 7 × 4 center grids, 10 m increasing east and
south from (90,210) and (120,210) in LAB-EN. Validate the shared column
before use. West owns exact seam queries. Nearest ties round to higher
index. Bilinear uses positive weights only, never crosses the break before
row 4, extrapolates or fills NA. Return tile, row, column, weights, method,
resolution, status and nullable accuracy. These diagnostic terrain samples
cannot resolve banking. Sampling an independent axis does not measure road Z.

Point tables are strict unquoted ASCII CSV, max 128 rows each. Survey
columns are id, side, station, branch, feature, lon, lat, ellipsoid_m.
Levels replace the final three with LAB-Z_m. Preserve raw records and
explicit station identity. Reject duplicate IDs, paint, adjacent branches,
unsupported metadata and unmatched or ambiguous measurements. Join by
identity and branch, never by relative distance. Only the three reviewed
ENG-006 branch frames and corresponding point identities enter construction.
Reference axes are supplied analytically. No arbitrary survey-axis import.

Tangent accepts explicit WGS84 synthetic origins within ±80° latitude,
±180° longitude, ±5000 m ellipsoid height, local ENU components ≤2000 m.
Convert longitude/latitude degrees and height via WGS84 ECEF, subtract
origin, rotate onto east/north/up unit vectors. Inverse uses the transpose,
eight latitude iterations and forward verification. Only the 35°N example
has independent PROJ controls. No Japanese CRS, geoid or epoch conversion.
At the qualified site require plane up within 1e-7 m of zero, add (100,200)
to ENU horizontal coordinates, then apply the ENG-008 +90° rotation and
(200,-100) translation. Separate LAB-Z observations alone supply road height.
The geometric inverse uses the tangent plane, independently of road height.

Retain ENG-006 fitting, ENG-008 registration and property decisions. The
persisted lineage adds immediate bracketing and slope inputs. Cubic records
include the neighboring controls used by endpoint and interior PCHIP slopes.
Plateaus can make a listed neighbor immaterial. Grade links both successive
sections. The E right-Z hypothesis uses only verified Z controls 10 and 20.
Raw missing data stays unresolved. Replacement values and dependent
properties require review. No uncertainty magnitude is invented.

## Trust and recovery

ReferenceRequest schema 6 binds exact manifests, grants, registration,
evidence hashes, geometry revision, visual scope and locks. The ENG-004
signed journal, synthetic issuer, execution limits, expiry, nonce and one-use
claim are reused. ENG-008 prepares the guarded source. Three new fixed
stages construct, inspect or inject the approved nonphysics sentinel fault.
The inspector measures saved mesh coordinates against independent ENG-006
truth and ENG-008 grid controls and reverses stored XY into geographic
coordinates. It checks provenance hashes and recalculates lineage with
shared code. Semantic checking is limited to this synthetic scene model.

Keep all existing objects, suspected physics data and aliases protected.
Only new isolated visual and evidence objects are permitted. Independent
verification precedes review, never acceptance. Trusted host recovery
uses references.host.recover on a verified private lab. Preserve failed
transactions. See [existing controls](GEO_REFERENCE.md) for 60 s stage,
16 MiB file, 96 MiB workspace, seccomp, process cleanup and private modes.
Same-user key access, writable deployment and pins, check/open races,
journal rollback, power loss, parser isolation, disk quotas and descendant
supervision still require hardened infrastructure. No hostile-file safety,
authenticated CEO identities or operational physics authority.

## PM-01 and PM-02 correction

Observed means an exact center value on this synthetic grid. Compare the
requested sheet E,N to the actual center, not just the number of contributors.
Tile-local [row,column,weight] triples and parallel [E,N] centers are in the
same order. Row grows south, column east. West owns the seam. Half-index
nearest ties go to the larger index. An off-center nearest value and any
nontrivial bilinear value are derived. Blocked samples have null height.
Resolution is 10 m, accuracy unknown. No camber authority.

Each admission scope binds case, package, decision records and revisions,
expiry and revocation checks, destinations, exact source metadata, operations,
byte counts and SHA-256. admission_sha256 excludes UTC for reproducible
plans. receipt_sha256 covers the complete record including actual receipt
UTC per file. Issuance obtains both from the batch it decodes. Re-admission
checks trusted grants and immutable fixture hashes again. Synthetic signed
approval binds the exact request. The fixed worker saves the receipt digest
alongside stable provenance and the independent validator checks both.
The lab writes receipt-irregular.json, receipt-hairpin.json,
receipt-provisional.json and receipt-corruption.json, with transaction links
in qualification.json. The old single receipt.json is historical.
