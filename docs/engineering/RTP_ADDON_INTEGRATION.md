# RTP tool and add-on integration analysis

Evidence scope: Cloud Blender 4.3.2 factory environment and synthetic geometry.
The CEO's installed modules/versions/authors/licenses are **not inventoried**.
Do not equate familiar product names with exact module identifiers or rights.
No third-party add-on was installed, enabled or newly imported for this work.

## Reuse and context

| Founder capability | Availability / recommendation | Context and validation limits |
| --- | --- | --- |
| Exact edge length / Edge Tools | Exact third-party tool unknown; deterministic anchored endpoint calculation is a candidate | Require fixed endpoint, measured length and axis constraints; no invented operator ID |
| Controlled extrusion / follow-face / angle | Built-in extrusion/transform macros exist; Edge Tools-specific workflow pending | Explicit edit-mode edge selection and reference frame; macro nested parameters in RNA; follow-face is not established by generic extrusion availability |
| LoopTools Curve / Relax | Third-party capability; installed module/version/API/license unknown | Selection/order, endpoints, locked axes, corner preservation and UI requirements require local inspection and approved synthetic comparison |
| Vertex Slide / proportional adjustment | Built-in `transform.vert_slide`, transform tools | Edit-mode selection, proportional settings/context must be bounded; no unrestricted context override API |
| Subdivision Surface | Built-in modifier type; levels metadata read by bridge | Stored/evaluated distinction mandatory; ENG-003 does not evaluate or apply it |
| Duplicate / separate | `mesh.duplicate_move`, `mesh.separate` RNA available | Edit mode, exact selection; object/mesh IDs and downstream dependencies change |
| Normals / Face Orientation / smooth shading | Stored normals inspected; Face Orientation is viewport display; shade_smooth RNA available | Shading is not geometry repair or physical accuracy; background viewport overlay not claimed |
| Material assignment | Built-in data API | Slot/polygon mapping observed; never dereference external textures in bridge |
| Follow Active Quads | Built-in `uv.follow_active_quads` | Actual background two-quad expected-result match; active quad and selected faces **and UV loops** required |
| UniV / UniV Straight / UV straightening | Third-party exact module/API/version/license pending | Do not import paid code or upload source; approved example comparison required |
| UV reference rectification / island scale/alignment | Built-in UV/transform primitives or deterministic 2D constraints | Material scale and distortion requirements are not yet approved |
| Cube Projection | Built-in `uv.cube_project` | Actual background finite-UV/unchanged-geometry smoke only; test cube_size=2 is not an RTP default |
| Terrain consolidation | `mesh.remove_doubles` / bmesh equivalents | Threshold and protected boundaries require explicit validation; RNA default is not approved policy |
| Curve conversion / Array / Curve modifiers | Built-in capabilities | Operator selection/context and modifier target paths need qualification; no guardrail asset or production method assumed |

`BLENDER_BUILTIN_RNA.json` contains the actual observed operator identifiers,
property types/defaults and enum choices. Macro POINTER properties identify nested
operators, not a complete flat parameter contract. Availability alone does not
establish headless context, deterministic output or scope safety. For most operators
execution remains untested; do not claim universal headless compatibility.

## Actual synthetic UV experiment

The fixed `bridge/blender/test_builtin_uv.py` creates two fresh quads, never opens
a project and never registers a tool. Follow Active Quads uses LENGTH_AVERAGE.
Expected UVs were explicit rectangles: first face [0,0]–[1,1], second [1,0]–[2,1].
Initial execution failed (exit 17, `No selected faces`). Inspection of Blender's
installed built-in operator source showed background execution checks UV selection.
The corrected script explicitly selects mesh faces and UV loops; actual output
then matched all eight expected UV coordinates and preserved every vertex.
Cube Projection with cube_size=2 and correct_aspect=False finished, produced eight
finite UV pairs and preserved geometry. Its output scale/layout was not generally
qualified. Both attempts and the successful JSON remain in local evidence.

No viewport/context override was necessary in this narrow fixture. Real meshes,
non-quads, sharp features, texture scales, multi-object edit context and founder
workflow equivalence need further controlled tests. Unsupported context, missing
active reference face and incomplete selection are meaningful failure conditions.

## Local add-on evidence still required

For Edge Tools, LoopTools and UniV, record exact name/module/version/author,
installation source/location, license and redistribution terms, dependencies,
Blender compatibility, operator IDs/parameters, selection/mode/UI requirements,
headless behavior, side effects and qualification status. Unknown fields remain
unknown; metadata alone does not prove licensing rights. Obtain vendor/public API
documentation or authorized metadata/source review without reverse engineering
restricted implementation. Do not publish paid packages, activation keys or
private paths. Strategy B (approved third-party use) remains unapproved.

The static inventory script parses literal bl_info or blender_manifest.toml only;
it never imports candidate modules. Dynamic metadata is explicitly unavailable.
The read-only in-session inventory reads already enabled module metadata without
importing additional modules or exporting their preferences. Run compatibility
tests only after exact tool/code/license approval and in isolated synthetic data.
