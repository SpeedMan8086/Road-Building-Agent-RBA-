# RTP construction baseline — CEO Sessions 02–03
Founder methodology, not yet implemented or fully validated. Source use is subject to permissions. Approved project examples remain primary craftsmanship evidence.

## References
Founder uses Japanese DEM (1 m/5 m grids), Google Earth/photorealistic 3D tiles, historical seasonal imagery, Street View and drive-along videos for different properties. Tiles are not necessarily raw LiDAR; grid spacing is not survey accuracy. Google/YouTube usage must be specifically authorized; do not build extraction dependency on them. Use permitted alternatives. Anchor both sides of obstructions, fill provisionally, flag and continue. Measure three stations on bends, five or more on complex corners. Compare from both directions and toggle overlays to identify displacement.

## Road
Start rectangle, face orientation checked. Set width using transverse edge length, extrude, fit both edges, use reliable points and cubic interpolation with boundary preservation. Q1 screenshots show LoopTools Curve cubic, boundaries enabled, regular off, Z locked, 100% influence; for elevation lock X/Y and allow Z. Typical elevation anchors 3–5 before, 6–12 through, 3–5 after. Avoid overshoot and preserve genuine bumps. Use clean quad strip and adaptive longitudinal spacing. Four Q2 benchmark counts (vertices/quads/triangles): 484/241/482, 414/206/412, 480/239/478, 502/250/500. These support V=2(F+1) for uninterrupted single-quad-wide strips; do not impose that identity on crowned or more complex sections.
Visual naming COURSE_VisualRoad_001 etc; example materials RoadWhiteLines, RoadNoLines, RoadWhiteLinesCracked. Visual visible/nonphysical, derived physics invisible/physical. Duplicate/separate, PHYSICS ROAD material (NULL texture in founder workflow), Z -0.001 m, subdivision 2–3 applied, 1ROAD_PHYSICSROAD_001. Exact modifier type and boundary/crease settings must be inspected. Validate after modifier/export.

## UV
Founder rectifies active quad edges, then Follow Active Quads and scales/translates island visually. UniV straightening for irregular wall/roadside boundaries. Cube projection about 6–18 for suitable seamless grass/wall-top textures (exact settings and scales unverified). Derive material profiles from examples; test stretching, seams and real scale.

## Infrastructure
Only after foundational road qualified. Extrude boundary by measured width/profile with follow-face where applicable. Example covered gutter 0.65 m, 0 degrees (example only, not default). Separate, material/UV, 1ROAD_Gutter_001. Roadside areas/sidewalks similar, with appropriate variation.
Walls stem from gutter or roadside outer boundary where appropriate. Extrude controlled angle, shape top with constrained Z adjustments, interpolate, relax selectively (founder cited 10–25 setting; exact meaning to verify), preserve sharp corners. Build caps/sides, assign face/cap materials, UV then join. 1WALL_COURSEWall_001. Reported wall angle 65–80 percent/degree ambiguity; do not assume units or datum.
Guardrail: derive nearby edge, duplicate/separate, convert to curve, array appropriate rail asset. Full guardrail and collision doctrine deferred.
Terrain: extrude outer boundary using varying angles and fit vertices to evidence; consolidate redundant geometry while preserving shape and shared edges. Name 1GRASS_COURSETerrain_001. Alternative constrained terrain meshing allowed as isolated prototype, requires CEO approval.

## Optimization and rejection
Founder precaution 60k polygons per object, exact ksEditor/export limit to verify including evaluated vertices, triangles and splits. Use approved benchmarks and specialist expertise. Reject unintended faceting, wrong normals, artificial high edges/bumps, inaccurate camber, gaps, holes and fall-through. Smooth shading does not correct geometry. Keep performance benchmarks separate from fidelity claims.

## Open technical questions
Units/coordinate system and actual Blender version; modifier settings; wall angles; guardrail assets/array/collision; UV scales; roadside naming; exporter/ksEditor limits; terrain prototype; simulator benchmark; immersive and vegetation technical standards. Resolve through authorized project inspection, CEO/specialist input or controlled tests.
