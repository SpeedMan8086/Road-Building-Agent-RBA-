# Proposed RTP construction tool registry

This is a specification, not an executable registry. No proposed mutation tool is
registered with the RBA. Structured records: `RTP_TOOL_REGISTRY.json` (schema 1).
Each record includes ID/name/purpose, inputs/outputs, version and phase scope,
implementation reference, selection/context/parameters, effects/side effects,
authority/validation/failure gates, example references and qualification status.
Empty `supported_blender_versions` means **no production-qualified version**.

Strategies: A built-in; B approved third-party; C deterministic bpy/bmesh equivalent;
D dedicated RBA tool; E defer. No B record is approved yet because the relevant
installed third-party modules, licensing and headless behavior are unknown.

| Capability | Strategy | Current evidence |
| --- | --- | --- |
| Exact edge length | C | Proposed anchored endpoint calculation; not implemented |
| Boundary extrusion distance | A | Built-in macro RNA observed; context/side effects need qualification |
| Angle/follow-face extrusion | D | Evidence-derived reference frames/profiles required; no guessed defaults |
| Horizontal/elevation interpolation | C | Proposed locked-axis deterministic implementation; compare founder's approved LoopTools output |
| Preserve verified controls | D | Proposed invariant service; not an implemented approval system |
| Relax boundaries | E | LoopTools module/method/corner preservation pending |
| Rectify reference UV quad | C | Proposed explicit 2D constraints; texture scale must be approved |
| Follow Active Quads | A | Actual two-quad Cloud expected-UV match; no general production qualification |
| UniV boundary straightening | E | Exact module/API/license and context pending |
| Cube Projection | A | Actual finite-UV/unchanged-geometry synthetic smoke; RTP scale pending |
| Consolidate terrain vertices | A | remove_doubles RNA available; protected boundary/shape tests required |
| Physics-versus-visual comparison | D | Proposed read-only correspondence analysis; naming is not collision proof |

All geometry/UV operations require future scoped CEO authorization, exact revision,
protected selection/anchors, checkpoint and recovery before mutation. Inputs must
be finite, dimensioned and evidence-backed. No text flag grants authority. Only
reviewed examples may populate `approved_example_references`; Yabitsu/Nanamagari
remain candidate benchmark sources until exact copies and permissions are approved.

Use built-ins when reproducible; avoid premature dependence on interactive tools.
Equivalent algorithms must be compared against founder outputs before adoption.
No registry entry changes construction sequence, unresolved wall/UV/physics
settings, financial limits or the read-only scope of ENG-003.
