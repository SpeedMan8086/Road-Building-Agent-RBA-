# ENG-005 construction laboratory

The reusable standard-library mathematics live in `construction/geometry.py`.
Blender adapters are fixed engineering-owned scripts. The production RBA
`doctrine.summary` dispatcher remains read-only. These tools do not reconstruct
real roads without approved evidence and future operational authority.

## Coordinates and contracts

Contract schema 2, tool version 0.2.0 uses meters and radians. Horizontal tangent
is (cos heading, sin heading, 0), left is (-sin heading, cos heading, 0), vertical
is +Z. Ordered pairs are left/right, with upward-wound quads. Positive crossfall
means left higher: atan2(left Z minus right Z, horizontal transverse width).
Station chainage is cumulative plan-view centerline arc length; segment parameter
u is dimensionless and global X is neither chainage nor u. Synthetic scene mesh
coordinates are world coordinates with identity object transforms; translated
and rotated seeds are baked into vertices. General transformed source editing
is not authorized by these fixture contracts.

`Segment` and `Sampling` are bounded typed geometry contracts. A
`ConstructionRequest` binds exact reviewed plan parameters and object/vertex/edge/
creation scope, source hash, semantic revision, approval ID and tool version.
Only five pinned synthetic plans are accepted by the Blender adapter. The math
functions support reusable inputs; arbitrary user plans are deliberately not an
operational mutation interface. Authority issuance is a separate explicit CLI
operation with synthetic identity, expiry, nonce and one-use execution budget.

## Tools and numerical scope

- `seed`: rectangular quad from center origin, heading, width and length.
- `edge_adjust`: horizontal width or 3D length; fixed left/right or midpoint;
  preserve boundary Z or signed bank. Incompatible locks are rejected.
- `extrude`: ordered terminal edge, explicit world displacement, heading and
  section dimensions; shared seam and original vertex/face prefix retained.
- `interpolate` / `shape_axis`: linear or shape-preserving cubic Hermite with
  weighted harmonic slopes, irregular parameter spacing, preserved anchors,
  horizontal XY with Z locked or elevation Z with XY locked. Sharp anchors force
  adjoining intervals linear. Scalar channels stay within anchor bounds;
  topology is separately validated. No LoopTools equivalence is claimed.
- `bank_section`: fixed horizontal width and center elevation, signed angle
  bounded to +/-0.35 radians. Rigid 3D rotation is deferred; it changes projected
  width and is a different operation.
- `strip`: line, circular arc and specified cubic S centerlines with linear
  width/elevation/bank profiles, anchor-preserving recursive sampling. The
  protected Touge plan composes seed, repeated terminal extrusion and banking
  using the adaptively selected sections. Interpolation has its own actual
  Blender qualification with locked source coordinates.

Widths are bounded to 0.01–30 m and coordinates to +/-10,000 m. Zero tangents,
nonfinite values, impossible offsets, duplicate stations, crossing boundaries,
inverted/degenerate faces and excessive sampling are rejected. The precommitted
`construction/fixtures/QUALIFICATION.md` and independent `oracle.py` define the
acceptance mathematics. The validator does not import the construction algorithm.
Small primitive tolerance is 1e-5 m; larger course tolerance is 3e-5 m, accommodating
Blender float32 persistence at these synthetic scales. These are not geographical
accuracy claims. Tangents join continuously; curvature and grade continuity are
not claimed where the explicit analytic segments change.

Sampling uses 0.020 m target chord error, 0.08 rad heading, 0.15 m width,
0.25 m elevation, 0.02 rad bank variation and 8 m maximum spacing, with 256 quads
and depth 20 caps. Independently reopened boundaries are checked at 33 points per
interval against a 0.025 m acceptance envelope. This is numerical sampling, not
a formal continuous error proof. A <=1 m uniform baseline includes the same
anchors. Approximately 220 m of synthetic Touge gives meaningful turns and profile
changes while remaining within bounded report, memory and process budgets.

## Preservation and independent verification

ENG-004's transaction engine performs claim, checkpoint, fixed worker execution,
independent Blender reopening, validation and recovery. Source, checkpoint,
candidate and recovered files are separate. Passing candidates await review;
there is no automatic acceptance. The source hash and semantic revision are bound
to issuance. Protected objects are compared by identity and full captured stored
semantics, not renamed away. The sentinel includes material, UV, transform and
modifier metadata. Actual deliberate sentinel corruption must fail validation.

Append retains the existing vertex/face prefix. Blender may reorder edge indices;
old edges are compared by canonical endpoint identities and stored edge properties.
Only explicitly modeled intrinsic selection/sharp attributes are permitted on
append targets; other attributes cause rejection. Auto texture-space bounds are
derived from the changed bounding box when `use_auto_texspace` remains true and
are compared as derived metadata. The approved append fixture has no material,
UV or modifier data; editing an attributed append target is not qualified.
Unrelated objects and collection/material/unit state remain exact.

## Security and reproducibility

The original Linux seccomp/socket/process-group restrictions, resource limits,
script and binary pins, link rejection, bounded paths/output/storage, no overwrite,
disabled automatic script execution and HMAC-backed journal remain enforced.
POSIX authority directory/key permissions now reject group/world access. Linux
workers use parent-death SIGKILL, qualified by an actual controlled process test;
this protects the immediate worker, not a complete descendant supervision service.
Namespace isolation was unavailable (bubblewrap uid-map restriction); the Landlock
probe returned ENOSYS. No host control was bypassed.

Same-user key access, filesystem races, whole-journal rollback, sampled storage
limits and sudden host/power loss remain production blockers. Hashes and ordinary
permissions are not a complete sandbox. Only known synthetic files are authorized.
Fixed fault injection is engineering-owned and absent from public request fields.
Windows Blender and installed third-party add-ons remain unqualified.

From repository root, after the documented offline Python environment setup:

```sh
python scripts/check.py
python scripts/check_construction.py --output-parent /absolute/approved/artifacts
python scripts/construction_lab.py --help
```

The qualification command creates a fresh lab, actual candidates, separate
verification process reports, wireframes and a failed candidate plus verified
recovery. Lab authority keys and binary projects stay in ignored local artifacts.
Use `construction_lab.py prepare`, `issue`, `execute`, and `recover` with their
`--help` options for separate trusted issuance and execution. Never transfer the
Cloud executable manifest unchanged to a Windows workstation.
