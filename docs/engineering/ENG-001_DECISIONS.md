# ENG-001 architecture decisions and limitations

Status: implementation submitted for management review; no production acceptance.
Authority: ENG-001 and North Star v1.0.0. Governing documents remain unchanged.

## Small installed package

Use `src/rba`, standard-library unittest and setuptools packaging. Pin the
available Cloud CPython 3.12.14 and setuptools 84.2.1 baseline rather than introducing a
framework, model SDK, database or geometry dependency. The wheel contains harness
code; doctrine remains an explicit external repository input, never an implicit
current-directory fallback. No runtime network calls or plugin installation.

Windows CI uses an explicit CPython 3.12.10 compatibility pin: the initial
3.12.14 Windows setup failed, and the Actions version manifest confirms no
Windows artifact for that patch but an x64 artifact for 3.12.10. Do not infer
production security acceptance from the availability of an older patch. ENG-002
must reconcile the actual Windows target and its supported Python distribution.
Actions use verified v6 commit pins with checkout credential persistence disabled.

`cli` handles human input/output, `tools` defines the fixed typed contract and
denial boundary, and `doctrine` validates read-only source documents. Geometry,
model reasoning, persistent policy/state, validation and Blender execution must
remain distinct future components, as specified in the management architecture.
No placeholder component pretends to implement those capabilities today.

## Integrity before every permitted dispatch

The harness pins exact SHA-256 bytes for 13 governing/context documents from main
`d5ee757`, including North Star v1.0.0. Read all documents and verify every digest
before returning a summary. Missing, unreadable, malformed or modified content
fails closed. Returned snapshots are frozen dataclasses with immutable tuples.
No cache bypasses a subsequent integrity check. Fixed relative names prevent a
tool caller from selecting an arbitrary document; linked path components and
Windows junctions are rejected. The CLI's repository root is trusted operator
configuration, not a production model tool parameter.

Pinning contextual documents (roadmap, engineering directive and project intent)
also detects unexpected context changes. They confer no production permission.
Legitimate management edits will intentionally require a reviewed pin update.
The pins cannot be supplied by tool requests or inferred from reference text.

These checks detect differences against trusted code, not authenticity if an
attacker can modify both code and documents. This implementation does not secure
the OS, authenticate the CEO, prevent Python monkey-patching in a compromised
process, or eliminate filesystem check/read races. Repository/process permissions,
authenticated approval records, signed/reviewed releases, protected deployment,
and stronger Windows reparse handling remain future safeguards. No geometry
writes may be enabled based solely on these ENG-001 checks.

## Read-only allowlist, unconditional mutation denial

Only `ToolRequest(ToolName.DOCTRINE_SUMMARY)` is accepted. Runtime type checks
reject dictionaries, raw strings and forged request types. Unknown tool names,
including write/save/shell/bpy requests, are denied with a reason. No dynamic
registry, eval/exec, generated Python, arbitrary shell interface, approval flag
or callback is exposed. The tool returns hashes/version and a false mutation flag;
it cannot construct, save, approve or advance an assignment.

This is deliberately narrower than a complete policy gate. Approval identity,
scope/revision/phase/budget checks, stop/pause, persistent attempt counters,
audit ledger, checkpointing and crash recovery are not implemented. Before any
write bridge is exposed, test these controls independently of model instructions.

## Smoke branch reuse

Inspected `codex/python-workflow-smoke` at
`457ee34f6b4b6b517e7ef52e907ce76219ecacbd`. Reuse its temporary UTF-8 JSON round-trip
test unchanged, its standard-library testing approach, Linux/Windows CI matrix,
read-only workflow permissions and original ignore rules. Extend ignores and
replace its workflow with installed-package tests, exact Python/backend pins,
action commit pins and a timeout. Write setup instructions for the new package.
Do not merge/cherry-pick its old README wholesale, because ENG-001 changes scope.
The original branch and PR remain untouched; management decides their disposition.

## Pinned headless Blender plan for ENG-002/003

Observed Cloud binary: Blender **4.3.2** (`blender --version` only). No scene test
or Blender integration was run in ENG-001. Use 4.3.2 as a candidate lab baseline,
not a declaration of the production target. First confirm the CEO's actual
Windows Blender/project version and compatibility requirements. If different,
select one exact reviewed version for both environments before integration.

For ENG-002, record the exact Linux/Windows distributions, official artifact
URLs, SHA-256 checksums and embedded Python versions in a reviewed lock manifest.
Artifact hashes are pending authorized acquisition/verification, not invented.
Install side-by-side in isolated lab directories from approved artifacts; do not
update the production installation or expand network access implicitly. Separate
the harness Python from Blender's embedded Python; communicate with typed JSON
over a bounded subprocess protocol, with fixed commands and no model code.

Run the pinned binary headlessly with factory startup, no user add-ons, a fixed
engineering-owned script and nonzero Python exception exit status. In a temporary
workspace create a synthetic quad, inspect exact topology/coordinates, save a
new `.blend`, reopen it in a fresh process and independently verify geometry and
scene metrics. Capture binary/Python versions, commands, exit codes and results.
Repeat on Windows. This is integration evidence, not simulator qualification.

ENG-003 should begin with read-only inspection and explicitly authorized isolated
tests for the future bridge. Before agent writes: trusted scoped approvals,
protected originals, path/symlink/junction escape tests, checkpoint-before-write,
output validation, rollback, interrupted-process recovery and persistent integrity
blocks. Do not expose arbitrary `bpy` or shell execution to a model. No technical
wall/physics/UV/export defaults are inferred from unresolved governing questions.

Lower Hakone Turnpike remains the first eventual road-layout assignment; exact
scope, reference rights, protected revision, budget, acceptance criteria and CEO
execution authority must be resolved before operational work.
