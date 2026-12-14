# Independent ENG-005 mathematical qualification specification

Committed before the construction library. All coordinates are synthetic meters;
angles are radians. No Hakone/reference geography is used. Numeric coordinate
comparison is 1e-5 m below 300 m scale (Blender float32 quantization may require
3e-5 m for the composed course; that explicit course tolerance is used throughout).

Frames: horizontal tangent T=(cos h,sin h,0), left L=(-sin h,cos h,0), up Z.
At center C, horizontal width w and crossfall b, left/right endpoints are
C +/- (w/2)L +/- (w*tan(b)/2)Z. Signed crossfall is atan2(deltaZ,w).
Station parameter is segment fraction u; chainage is integrated planar centerline
arc length, never global X. Source mesh vertices are paired left/right in station
order. New faces (L_i,R_i,R_next,L_next) must point upward.

## Exact primitives

- Seed: C0=(0,0,0), h=0, length4,width6 -> [(0,3,0),(0,-3,0),
  (4,3,0),(4,-3,0)], faces[(0,1,3,2)], V4/E4/F1/T2.
- Rigidly translated/rotated seed: C0=(10,20,2), h=pi/2,length3,width4 ->
  [(8,20,2),(12,20,2),(8,23,2),(12,23,2)], same topology.
- Extension from seed terminal (2,3): center displacement (5,0,.5), width6,
  h=0 -> appended [(9,3,.5),(9,-3,.5)], face(2,3,5,4); V6/E7/F2/T4.
  Turning extension: from center(9,0,.5) to (13,2,1), h=atan2(2,4),width6;
  exact pair = (13,2,1) +/-3*(-2/sqrt20,4/sqrt20,0).
- Edge3D anchored: A=(0,0,0), B=(3,4,0), target10, A fixed -> B=(6,8,0).
  Symmetric3D target10 -> A=(-1.5,-2,0), B=(4.5,6,0).
- Width lock-Z: L=(0,3,.3),R=(0,-3,-.3),target8 -> (0,4,.3),(0,-4,-.3).
  Width keep-bank, keep-center: same inputs -> (0,4,.4),(0,-4,-.4).
  Anchored left, lock-Z target8 -> L unchanged,R=(0,-5,-.3).
- Fixed-width banking width6 centerZ2: b=atan(.1) -> leftZ2.3,rightZ1.7;
  negative gives left1.7/right2.3; zero gives2/2. XY unchanged.
  Rigid rotation is distinct and deferred; fixed-width mode is mandatory.
- Interpolation parameter knots [0,2,5,9], verified indices[0,1,3].
  Horizontal Y anchors[0,3,0], X=parameter, Z input[0,.2,.7,1].
  Linear Y at5=12/7. Cubic is bounded shape-preserving Hermite; at5 must
  remain in[0,3], anchors exact, Z bit-identical. Independent Hermite formula
  and derivatives are specified in oracle.py (not construction implementation).
  Vertical Z anchors[0,1,2], X/Y bit-identical, linear Z at5=10/7.
  Sharp-anchor mode uses linear interpolation in adjacent intervals.

## Analytic shape definitions

Line local position (length*u,0), heading0. Circular local position
(R*sin(theta*u),sign(theta)*R*(1-cos(theta*u))) with signed heading theta*u
(the X term uses absolute theta in position). Segment heading/translation rotate
that local curve. Radius must exceed maximum half-width plus a safety margin0.1m.
S-curve local position (L*u,A*(3u²-2u³)), derivative(L,6A*u*(1-u)); tangent
returns to its initial heading at both ends, curvature changes sign continuously
at u=.5. No claim of curvature continuity at joins to circular/line segments.
Widths, elevations and bank interpolate linearly in each segment's u; every
segment endpoint and required u in [0,.25,.5,.75,1] is a protected analytic anchor.

Standalone S: origin(0,0),heading0,L60,A12, width6->7,z0->3,bank-.06->.06.
Standalone hairpin: origin(0,0),heading0,R25,theta pi,width6->7,z0->4,
bank .04->-.04. Exact end center(0,50), tangent(-1,0), radius safely>half-width.
Invalid hairpin: R2,width6 is prohibited (inner radius negative).

Touge: protected existing center segment(-4,0,0)->(0,0,0), width6,bank0.
Append a seed length4,width6,z0. Append a graded straight length5,z0->.5.
Then line length20,width6->6.2,z.5->1,bank0->.03;
left circular R35,theta pi/4,width6.2->6.5,z1->2,bank.03->.06;
S L60,A12,width6.5->7,z2->5,bank.06->-.04;
left hairpin R25,theta pi,width7->6.5,z5->9,bank-.04->.05;
exit line length20,width6.5->6,z9->10,bank.05->0.
Each segment starts at the prior endpoint/heading. Preserve the protected first
four vertices and first face exactly; share its terminal edge, never duplicate
seam vertices. Main-road object identity and all sentinel data remain protected.
The course is about220m, small enough for <=256 quads and quadratic independent
intersection checks; no polygon count is itself a quality target.

## Adaptive and uniform acceptance

Maximum planar boundary chord/interpolation error .025m; construction targets
.020m to allow float/persistence margin. Maximum heading change .08rad, width
change .15m, center elevation change .25m, bank change .02rad and spacing8m.
Always include required anchors. Maximum256 quads, recursion20, no silent
truncation. Uniform comparison uses <=1m planar-arc spacing with the same required
anchors and measures the same independent errors. Dense reference samples plus
analytic circular sagitta validate error; report measured sampling resolution.
No claim of a proof for arbitrary unseen curves or a production error bound.

For N stations expect V2N,E3N-2,FN-1,T2(N-1), boundary2N,interiorN-2, one
component, zero loose/nonmanifold elements, positive areas/upward normals. Require
no coincident vertices, crossing nonadjacent edges or overlapping quad interiors.
Compare actual reopened coordinates and local frame widths/banks at every station,
plus 32 evenly spaced reference samples per interval for interpolation error.
Use 1024-panel Simpson integration per S segment as independent chainage reference.
Zero/tight radii, NaN/inf, duplicate/reversed parameters, ambiguous edge selection,
incompatible locks, impossible offset, overlapping route and exceeded budgets deny.

Synthetic correctness is not real-world fidelity, LoopTools equivalence, physics,
UV, simulator or production security qualification.
