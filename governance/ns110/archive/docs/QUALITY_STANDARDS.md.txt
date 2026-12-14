# Quality standards — baseline
Fidelity first; optimized geometry always. Treat Yabitsu and Nanamagari approved examples as craftsmanship references, not absolute geographic ground truth. Prioritize driving-critical alignment, width, elevation, banking and bumps; environment-critical boundaries and infrastructure; then minor detail. No unsupported centimeter guarantees. Per-project tolerances must reflect source accuracy and CEO review.

## Qualification
- Evidence: permissions, spatial registration, units/datum, acquisition dates, measurement and uncertainty; independent corroboration where practicable. Preserve real irregularities, remove artifacts. Check uphill/downhill and compare actual driving evidence where authorized.
- Road: correct orientation, continuous quads (two boundary vertices per station when sufficient), adaptive density, preserved anchors and locked axes, clean triangulated surface, no unintended degeneracy, spikes, gaps or seam discontinuities.
- Physics: verify visual/physics correspondence after actual modifiers, 0.001 m offset and triangulation. Validate collision and visibility in the intended simulator, not by naming alone.
- Infrastructure: shared boundary continuity, correct profiles, materials/UVs and naming; prevent holes and unintended overlaps. Intentional sharp wall features retained.
- UV: orientation, scale, continuity, material-appropriate mapping and distortion inspection.
- Optimization: evaluated vertex/face/triangle counts, export vertex splitting, performance benchmarks. Founder precaution: 60k polygons per object; exact exporter/ksEditor limit unverified; test rather than claim. Use safe splitting and seam checks.
- Review: screenshots, before/after comparisons, numerical measurements and direct Blender file inspection. Simulator checks required at appropriate qualification stages. Never mark skipped or mocked checks as passed. Critical holes, unauthorized changes, major fidelity failures or corruption block acceptance; CEO alone accepts.

## Status
A completed submission can contain explicitly flagged unresolved issues for review but cannot claim phase qualification until material blockers are resolved or explicitly accepted by CEO. No scoring weights, universal numerical tolerances or FPS target are ratified yet.
