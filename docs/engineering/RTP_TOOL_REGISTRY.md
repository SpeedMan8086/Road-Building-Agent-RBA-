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
| Exact edge length | C | ENG-005 engineering-only edge_adjust qualified on synthetic cases |
| Boundary extrusion distance | A | Built-in macro RNA observed; context/side effects need qualification |
| Angle/follow-face extrusion | D | Evidence-derived reference frames/profiles required; no guessed defaults |
| Horizontal/elevation interpolation | C | ENG-005 linear/PCHIP locked-axis synthetic qualification; founder comparison pending |
| Preserve verified controls | D | Proposed invariant service; not an implemented approval system |
| Relax boundaries | E | LoopTools module/method/corner preservation pending |
| Rectify reference UV quad | C | Proposed explicit 2D constraints; texture scale must be approved |
| Follow Active Quads | A | Actual two-quad Cloud expected-UV match; no general production qualification |
| UniV boundary straightening | E | Exact module/API/license and context pending |
| Cube Projection | A | Actual finite-UV/unchanged-geometry synthetic smoke; RTP scale pending |
| Consolidate terrain vertices | A | remove_doubles RNA available; protected boundary/shape tests required |
| Registered reference handoff | D | ENG-008 fixed synthetic visual strips only |

All geometry/UV operations require future scoped CEO authorization, exact revision,
protected selection/anchors, checkpoint and recovery before mutation. Inputs must
be finite, dimensioned and evidence-backed. No text flag grants authority. Only
reviewed examples may populate `approved_example_references`; Yabitsu/Nanamagari
remain candidate benchmark sources until exact copies and permissions are approved.

Use built-ins when reproducible; avoid premature dependence on interactive tools.
Equivalent algorithms must be compared against founder outputs before adoption.
No registry entry changes construction sequence, unresolved wall/UV/physics
settings, financial limits or the read-only scope of ENG-003.

ENG-005 adds six `rtp.eng005.*` engineering specification records for seed,
dimensional adjustment, terminal extrusion, interpolation, banking and adaptive
strips. These have actual Cloud synthetic evidence, described in
[construction contracts](ROAD_CONSTRUCTION_ENGINE.md). No record is an active
production tool. Infrastructure extrusion and third-party equivalence remain deferred.

ENG-006 maps management labels RBA-GEO-007 through 014 to `rtp.eng006.fit`,
`asymmetry`, `correspondence`, `constrained`, `camber`, `continuation`, `deviation`
and `provisional`. These are bounded engineering implementations and specifications,
not active autonomous tools. See [boundary contracts](BOUNDARY_RECONSTRUCTION.md).
Survey frames establish pairing explicitly; no arbitrary point-cloud solver,
LoopTools equivalence or real-world accuracy is qualified.

ENG-007 visual appearance remains engineering-only. Physics-related records
are archived under historical_research by CEO-2026-12-14-PHYSICS-SCOPE.
The CEO exclusively owns physics. Protect existing, suspected and shared
data. ENG-008 adds [registered visual evidence](GEO_REFERENCE.md).
The operational dispatcher remains read-only.

ENG-009 adds [offline package intake](REFERENCE_PACKAGES.md) under
rtp.eng009.package. Only fixed synthetic inputs are qualified. No operational
retrieval, real dataset use or production mutation is enabled.
