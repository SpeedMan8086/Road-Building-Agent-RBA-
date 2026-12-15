# ENG-009 • Windows handoff

Only Linux Cloud was available. The reported QR link supplies no Windows
execution target here. Windows Blender, founder add-ons, exporter and simulator
remain unverified. Do not follow superseded physics steps in older handoffs.

1. In an authorized Codex Local Windows session follow
   [scoped onboarding](../docs/engineering/RTP_WORKSTATION_ONBOARDING.md).
   Confirm the private lab root and available space. Use Get-Command blender
   and approved installation records. Record exact file version, installation
   provenance and Get-FileHash -Algorithm SHA256 privately.
2. Run the following against explicitly selected directories only. Keep the
   new report outside Git. Inspect manifests and permitted metadata for Edge
   Tools, controlled extrusion, LoopTools Curve and Relax, UniV Straight,
   built-in UV and Follow Active Quads tools, scripts, presets and exporter.
   Capture version, module, author, license, operator parameters and context.
   Leave unknowns blank. No add-on execution or preference changes.

```powershell
python scripts/inventory_local_addons.py --root $ApprovedAddonRoot --output $PrivateNewInventory
python scripts/check.py
```

3. Fill the private [Windows template](../docs/engineering/WINDOWS_LAB_MANIFEST.template.json)
   with build, embedded Python, installation hashes, isolation and review
   reference. Obtain independent review and exact CEO approval. The Linux
   runner cannot be repointed at Windows. Require an approved equivalent
   sandbox with Job Objects, restricted file access and verified cleanup.
4. Only after those gates and a reviewed port, run the approved synthetic
   visual sequence including python scripts/check_references.py --output-parent
   with the absolute private artifact root. Expect transactions containing
   worker/candidate.blend and verification/snapshot.json plus numerical.json
   and qualification.json at lab root. Compare the three visual results,
   source protection and verified corruption recovery against Cloud.
5. For a later separately approved founder benchmark copy, compare asphalt
   edges, width, signed bank, grade transitions, anchor residuals, density,
   materials, UV direction, reference quad, scale, repeat and seams. Record
   visual impacts for CEO review. No physics operations, production access,
   copying, export, simulator execution or data upload under this handoff.

6. For reference intake, identify only the names and ownership of separately
   approved private delivery roots. Do not inspect real payloads. Review
   [JP-P01](../docs/engineering/ENG-009_PILOT.md) and obtain distinct receipt
   and processing decisions before access. Never publish paths or credentials.
   The synthetic check also writes receipt.json. Confirm hashes, angular
   residuals, matching tile seams and the provisional right-Z state.
