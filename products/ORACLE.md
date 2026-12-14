# ENG-007 independent acceptance specification

All inputs are synthetic. Identity transforms, metres, Z up, paired left/right
vertices and quads [2i,2i+1,2i+3,2i+2]. The source must pass inspection before issue.
Use ENG-005 seeds and terminal extrusions, plus the full independently specified
ENG-006 irregular_s survey B (25 quads, all locked controls, 257 reference stations
plus controls, inherited boundary limits). The sentinel and all original material
IDs including shared and unused examples retain stored semantics.

| ID | Paired stations | Material regions by zero-based face | Mapping |
|---|---|---|---|
|001| X=0,4,8 Y=±3 Z=0 | White both | Follow |
|002| X=10±2 (left smaller), Y=20,23,26 Z=2 | Plain both | Follow |
|003| survey B | White 0..7, Plain 8..15, Cracked 16..24 | directional |
|004| X=0,4,9 Y=±3 Z=0,0,0.5 | White then Plain | directional |
|005,006| first and second quads of 004 separately | White, Plain respectively | directional |

White = RoadWhiteLines, Plain = RoadNoLines, Cracked = RoadWhiteLinesCracked.
U increases left to right. V increases along travel. White spans 1 and repeats
every 4 m, Plain spans horizontal width/2 and repeats every 2 m, Cracked spans
1 and repeats every 3 m. Use 3D distance between section midpoints, reset V
only at material transitions. Expected face loops (0,v),(span0,v),(span1,w),(0,w).
001 first [(0,0),(1,0),(1,1),(0,1)], second adds (0,1).
002 first [(0,0),(2,0),(2,1.5),(0,1.5)], second adds (0,1.5).
Actual LENGTH_AVERAGE propagation required for 001/002. Compare built-in on B
separately. Validate all loops, positive orientation, continuity and scale 1e-5.
Each visual has only used slots in first occurrence order. Keep visual vertices,
indices and protected fields exact after storage. No physics UVs or creases.

Each visual i has one independent 1ROAD_PHYSICSROAD_i with PHYSICS ROAD only.
World Z minus 0.001 before subdivision. Compare level 0, SIMPLE 2/3 and
CATMULL_CLARK 2/3 with PRESERVE_CORNERS, creases off, UV smoothing NONE.
For n quads and k=2^level expect (nk+1)(k+1) vertices, nk(k+1)+k(nk+1)
edges, nk² quads and 2nk² triangles. Visual 004 and chunks must share the
x=4 section exactly. Compare separate and joined seams at all k+1 points.

Mandatory planar 001/002 eligibility requires a level 2 or 3 profile with no
invalid topology, gaps, reversed triangles or crossing above visual. For all
cases require full sampled coverage and <=1e-5 m anchor, XY, boundary, seam,
width and elevation drift, <=1e-5 rad bank drift, <=0.0001 m vertical surface
error against translated visual triangles. Check every physical vertex and
triangle centroid by vertical projection and reverse coverage at visual triangle
centroids. At these coordinates float32 resolution is below 5e-6 m. The surface
allowance is one tenth of the offset. These are lab thresholds only. Drift
on curves and at the sharp grade break is an experimental result, never grounds
for relaxing limits. Reject invalid source, mirrored UV, material corruption,
wrong baseline offset, alias or sentinel change. Retain failed candidate.

Dependency experiment on 001 level zero: appearance-only shift all V by one
repeat keeps physics current. Raising final pair by 0.125 m makes prior
physics stale. A separately authorized rebuild from that exact stale file
must retain the edited visual and replace only its derivative. No export.
