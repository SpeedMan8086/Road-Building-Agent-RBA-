# ENG-003 read-only inspection boundary

The bridge is engineering-only `bridge/` tooling, separate from the installed
`rba.tools` dispatcher. Package 0.1.0 remains read-only. No production or hostile
file is authorized. North Star and all thirteen document pins remain unchanged.

## Reproduce

Use the accepted Cloud candidate, Python 3.12.14, setuptools 84.2.1 and no new
dependencies. From the checkout root:

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
.venv-test/bin/python -m pip install --no-index --no-deps --find-links dist rtp-rba==0.1.0
.venv-test/bin/python scripts/check.py
mkdir -p artifacts/eng003
.venv-test/bin/python scripts/prepare_bridge_fixtures.py --blender /usr/bin/blender --output-parent /workspace/Road-Building-Agent-RBA-/artifacts/eng003
```

Preparation prints a private `host_config.json` path. Substitute that exact path:

```sh
.venv-test/bin/python scripts/inspect_fixture.py --host-config /absolute/generated/host_config.json --fixture road001
.venv-test/bin/python scripts/inspect_fixture.py --host-config /absolute/generated/host_config.json --fixture rtp_scene001
.venv-test/bin/python scripts/check_bridge.py --host-config /absolute/generated/host_config.json
```

The checker runs both actual inspections and a deliberately reduced object limit
that must fail **inside Blender** with exit 17. Use a fresh prepared config for
each qualification run: existing negative-config/qualification outputs are never
overwritten. `scripts/check_blender_lab.py` remains the accepted ENG-002 regression.

## Authority and inputs

The trusted engineer configuration fixes two synthetic IDs, exact file hashes,
fixture/output roots, executable and limits. It is not a model request or CEO
authentication service. The request contains only enum fixture ID and `stored`
mode; no path, callback, code, approval, save or edit field is accepted. The
configuration must come from authorized fixture preparation, not external data.

`bridge/script_pins.json` pins the fixed inspector/creator, supporting bridge code,
probe and independent expectation file. Verify before/after every inspection;
engineering edits require explicit reviewed pin updates, never automatic refresh
by a running CLI. Binary/embedded-Python verification retains the ENG-002 candidate
and provenance gaps. Doctrine is validated before and after inspection.

Preflight rejects traversal, links/junctions, alternate streams, non-regular or
oversized input, unknown IDs, mismatched hashes and existing outputs. The host
makes an exclusive bounded copy in a unique workspace and requests read-only
permissions on the copy. Original and copy hashes are checked again on successful
and failed execution; any discrepancy is critical. Originals are never saved.

## Bounds and process behavior

Defaults/hard maxima: input 16 MiB; combined captured stdout/stderr 1 MiB per
process; machine/human/audit reports 2 MiB each; timeout 60 seconds; 32 objects,
4096 vertices, 4096 faces, 16384 UV/face-loop records. Derived bounds also cap
collections, scenes, edges and material/modifier records. Limits may be lowered
by trusted configuration, never raised by the request. Exceeding a bound denies
the operation; no silently truncated response is labelled complete.

Subprocesses use argument arrays, disabled autoexec/UI loading, factory startup,
exception exit 17, a controlled working directory and sanitized HOME/config/scripts
and environment. The bounded pipe readers retain no more than the raw output cap.
Logs are separate bounded files, not unlimited fields in audit JSON. Report files
are monitored and size-checked before parsing. JSON rejects duplicate keys and
non-finite values; host validation checks identities, types, indices, counts,
bounds, topology consistency, UV loop records and contradictory statuses.

On POSIX, children start a new session and timeout/output failures SIGKILL their
process group. A controlled test includes a sleeping descendant and confirms it
is no longer running on Linux. Windows uses a new process group and best-effort
`taskkill /T /F`, with direct kill fallback. Windows Job Objects and complete
descendant containment are not implemented. Timed-out/limited processes cannot
return successful inspection results.

## Inspection meaning

Results separate observed stored Blender properties, derived topology/triangles/
bounds/areas/normals and name-based candidate roles. Local vertex data and derived
world bounds are distinct; no evaluated modifiers/dependency-graph operations are
requested. Modifier settings are allowlisted (SUBSURF levels only initially);
other settings are explicitly unsupported. Non-mesh objects retain inventory and
transforms with mesh inspection unavailable.

Open boundaries are not defects by themselves. Branching boundary chains,
non-manifold incidence, loose elements, near-zero face-area candidates (1e-12
local-unit² threshold) and missing material slots are reported, not repaired.
True road width, camber, collision behavior, real-world accuracy and driving
quality remain unavailable. No general identical-topology assumption is made.

## Remaining limits

Only known, hash-approved synthetic fixtures are permitted. Reject external
libraries/media when inspecting; never explicitly load texture files or add-ons.
Blender may parse linked data before Python can reject it: disabled autoexec is
not a parser/filesystem/network sandbox. Known fixture generation/provenance and
exact hashes are therefore essential; **real-project and hostile-file use is
blocked** pending containment work. No network-denial sandbox for Blender is
claimed beyond the unchanged Cloud network policy.

Preflight file races, executable replacement, unpinned shared libraries, process
groups deliberately escaped by descendants, memory/disk quotas and comprehensive
Windows reparse handling remain gaps. A compromised trusted configuration/harness
can undermine these checks. ENG-004 must address scoped approvals, containment,
checkpoint/rollback and recovery on synthetic data before protected writes.
