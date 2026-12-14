# ENG-008 independent analytical acceptance, revision 1

Synthetic meters only. The preexisting ENG-006 fixtures/QUALIFICATION.md and
fixtures/oracle.py under boundary define the truth and all error/topology limits
for B, C and E without edits. Survey and levels are separate synthetic point
tables split from these fixtures, not independent field surveys. Increasing
parameter, explicit survey branch and side, all supplied components locked.
Only b has sharp controls at 10,12,14,28,30,32. No extrapolation.

A. Local grid E,N,H maps to Blender (200-N,E-100,H), LAB-Z, scale 1.
Controls (100,200),(110,200),(100,190) map to (0,0),(0,10),(10,0).
Held out (107,196,3),(95,160,-1) map to (4,7,3),(40,-5,-1).
Forward and inverse max 1e-8 m. Reject near-collinear, scaled, mirrored,
wrong axis/unit/datum or inconsistent controls and checkpoints.
Separate WGS84 geodetic example at equatorial zero origin, degrees lon,lat
and ellipsoid height m. (0,0,10) gives ENU (0,0,10).
At (.001,0,0), using equatorial circle radius 6378137 m, expect
(111.31949078762194,0,-0.0009714458179684094). Max 1e-7 m, inverse
1e-10 degrees. No datum conversion between these experiments.

B. Center grid E=90+10j, N=210-10i, z=2i+j-4 plus a step of 4 at
row 4 onward. Missing (5,5). Nearest ties toward increasing index.
(90,210)=-4, (95,205) nearest -1 and bilinear -2.5 equal quarters,
(110,180)=4, (110,170)=10, (150,150)=18. Block bilinear across
the step, at (135,155) and any positive nodata contribution. No extrapolation.
Absolute error <=1e-10 m. Coarse comparison only, never derive bank here.

C/D/E. Isolated visual strips b (23 XY,23 Z), c (17,17), e (11,10).
Expected width endpoints 5.5/6.3,6/6.6,5.4/5.9 m respectively.
Left minus right height +0.3 to -0.3 m. Match reopened locked components
to float32 input at stored precision, inverse grid error <=1e-5 m,
midpoint grade against analytic differences per axis chord <=1e-5.
Only E right Z at 15 may be linear between 10 and 20, expected 0.30,
always provisional and review required. Conflict, paint, branch mismatch,
unapproved gaps or invalid rights must block. One RoadWhiteLines slot,
RoadUV U left/right 0/1, V cumulative 3D midpoint length /4, error <=1e-5.
No other object or shared mesh changes. F move only protected nonphysics
sentinel vertex by +0.25 Z. Require independent rejection and recovery with
byte and semantic equality. A physics-named nonroad guard and its alias
must remain identical even in this failed candidate.
