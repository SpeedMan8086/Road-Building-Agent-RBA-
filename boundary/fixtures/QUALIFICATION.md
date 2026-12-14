# Independent ENG-006 synthetic acceptance specification

Established before implementation. SI meters/radians; travel follows increasing
survey parameter s. Explicit survey frames establish cross-section correspondence,
not a claim that the survey reference axis is the road midpoint. Each observation
has a unique ID, side, station s, branch ID, XYZ availability, synthetic source,
physical-asphalt feature, status and component locks. Unequal sample counts and
spacing are intentional. No matching by index or normalized side length is valid.

Reference frames: A is straight for s=0..10 then a left circular arc R=30,
angle (s-10)/30 through pi/3; total s=10+10pi. B is x=s,
y=8*(3*(s/40)^2-2*(s/40)^3), heading=atan(48*(s/40)*(1-s/40)/40),
s=0..40 (s is longitudinal parameter, NOT chainage). C is a left semicircle R=18,
s=0..18pi (arc length), with unequal inner/outer boundary lengths. D is the A
frame rotated by pi/6 and translated (15,-8,2), with protected approach s=-4..0.
E is a straight 30 m frame. Rotations affect XY only; datum Z is added explicitly.

Left offset is positive; right negative, independent from the survey axis.
A/D offsets: left=3+0.3*s/L, right=-(2.2+0.5*s/L).
B offsets: left=3+0.3*s/40, right=-(2.5+0.5*s/40).
C offsets: left=2.7+0.2*s/L, right=-(3.3+0.4*s/L).
E offsets: left=3+0.2*s/30, right=-(2.4+0.3*s/30).
Z left/right = datum + 0.02*s + bump(s) +/- 0.15*(1-2*s/L).
B bump is piecewise linear: 0 until 10, +0.15 at 12, 0 at14, 0 at28,
-0.12 at30, 0 at32, 0 thereafter. Both boundaries must include sharp controls
at 10/12/14/28/30/32; no smoothing away peaks or grade breaks. Other bumps zero.
Signed crossfall is atan2(Zleft-Zright, projected lateral width).

A width edits: preserve every left point, move right offset outward by 0.4 m.
Fixed-Z leaves right Z unchanged; fixed-bank sets right Z = left Z -
(new_width/old_width)*(left Z-old right Z). Compare both actual candidates.
B axis qualification: four source stations 0,10,20,40; horizontal source has
correct Z and perturbed interior XY; vertical source has correct XY and perturbed
interior Z. Only permitted components at interior indices 2..5 may change.
C correspondence must preserve each supplied s and branch; no nearest-branch
shortcut. Wrong branch, absent station, multiple-match indicators, skew >1e-5 m,
negative width, or radius <= largest inward offset is unresolved/denied.
D seam at s=0 must match both protected endpoints within 1e-5 m; no snapping,
existing four vertex positions and first face unchanged at stored precision.
E missing right Z observation at s=15 is bounded by verified Z at s=10 and20.
Only that property on (10,20) is provisional under linear hypothesis. No numerical
uncertainty bound or confidence percentage is asserted. Both boundary endpoints
and all observed components remain preserved. Missing unbounded Z, conflicting
anchors, painted-only edges, or a gap without explicit authorization is denied.

Numerical acceptance: observation component/anchor/axis/seam tolerance 1e-5 m
(stored protected components bit-identical). Held-out reference boundary error
<=0.04 m, lateral width error <=0.04 m, elevation error <=1e-5 m and bank error
<=0.001 rad. Reference comparison uses 257 independent stations plus every
observation and sharp station, linear interpolation on actual reopened mesh.
Fit residuals at input observations are reported separately from held-out errors.
Report per side max/mean/RMSE/nearest-rank p95, signed lateral and vertical residuals,
closest-segment distances, anchor/width/bank/seam errors and missing/coverage counts.
No synthetic tolerance implies future real-world accuracy.

Sampling target 0.01 m per-side chord deviation, maximum spacing 4 parameter units,
width/elevation/bank changes <=0.2 m/0.2 m/0.03 rad, 256 faces/depth18 cap.
All input control stations retained, including one-sided controls. Uniform <=0.5
parameter-unit baseline includes the same mandatory stations. Report accuracy for
both, without requiring a reduction. Continuous pair topology V=2N,E=3N-2,Q=N-1,
T=2(N-1), boundary=2N, interior=N-2, one component, zero loose/nonmanifold elements,
positive areas/upward normals, no crossings/duplicates/unintended face overlap.

Evidence records in observations.json are generated once from independent analytic
functions in oracle.py, not a construction solver. The worker consumes observations
and explicit frames, never the oracle reference function. The independent verifier
compares reopened geometry with these analytic definitions. Complete candidates
await review. Missing-property candidates persist provisional review-required
metadata; unresolved data must not produce an accepted or complete candidate.
Actual fixed sentinel corruption must fail and recover checkpoint byte/semantics.
