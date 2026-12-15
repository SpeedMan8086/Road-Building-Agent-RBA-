"""ENG-005 Windows receipt checks only. No process launcher or approval authority."""
import re
from bridge.geometry import covers_faces
from bridge.contracts import LabError
from construction.contracts import ConstructionRequest
from construction.validation import qualify_source, validate
from mutation.contracts import re
from bridge.geometry import covers_facesvision, sha

STEPS = ("create", "source", "mutate", "candidate")
BANNER = "Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)\n\nBlender quit\n"
SAVE = 'Info: Saved as "candidate.blend"\r\n'


def transcript(step, work, code, raw):
    if (step not in STEPS or type(code) is not int or code != 0
            or type(raw) is not bytes or len(raw) > 65536):
        raise LabError("Bad primitive process result")
    if step != "create":
        stamp, _, raw = raw.partition(b" ")
        if not re.fullmatch(rb"00:[0-5][0-9]\.[0-9]{3}", stamp):
            raise LabError("Unexpected primitive read time")
        prefix = f' blend            | Read blend: "{work / "input.blend"}"\n'
    else:
        prefix = ""
    expected = prefix + (SAVE if step in ("create", "mutate") else "") + BANNER
    if raw != expected.encode():
        raise LabError("Unexpected primitive diagnostic")


def _materials(snapshot):
    objects = snapshot["objects"]
    names = sorted(o["name"] for o in objects)
    if (len(names) != len(set(names)) or len(snapshot["scenes"]) != 1
            or sorted(snapshot["scenes"][0]["objects"]) != names):
        raise LabError("Unbound primitive scene objects")
    materials = snapshot["materials"]
    if (len(materials) != 2 or materials[0]["name"] != "Material"
            or materials[0]["properties"]["use_fake_user"] is not True
            or materials[1]["name"] != "Sentinel_Material"
            or materials[1]["properties"]["use_fake_user"] is not False):
        raise LabError("Unexpected primitive material retention")


def source(snapshot, report, pid, digest):
    """Run before any fixture registration, even when the worker claims success."""
    _materials(snapshot)
    result = qualify_source(snapshot)
    _check(report, result, pid, digest)
    return result["after_revision"]


def _check(report, result, pid, digest):
    if (type(pid) is not int or pid <= 0 or result["status"] != "passed" or result["errors"]
            or revision(report) != revision(dict(result, pid=pid, input_sha256=sha(digest)))):
        raise LabError("Contradictory primitive inspection")


def candidate(before, after, request, report, pids, source_digest, candidate_digest):
    """Additional checks after journal authorization, never a replacement for it."""
    if (tuple(pids) != STEPS or any(type(p) is not int or p <= 0 for p in pids.values())
            or len(set(pids.values())) != len(STEPS)):
        raise LabError("Missing or reused primitive process")
    if (type(request) is not ConstructionRequest or request.plan_id != "primitives"
            or request.source_sha256 != sha(source_digest) or candidate_digest == source_digest
            or request.geometry_revision != revision(before)):
        raise LabError("Unbound primitive request")
    request.checked()
    _materials(before)
    _materials(after)
    qualify_source(before)
    result = validate(before, after, request)
    _check(report, result, pids["candidate"], candidate_digest)
    measurements = result["metrics"]
    names = request.scope["create_objects"]
    if (len(names) != 11 or sorted(measurements) != names
            or sum(m["vertices"] for m in measurements.values()) != 48
            or sum(m["quads"] for m in measurements.values()) != 13
            or len(after["objects"]) != 17):
        raise LabError("Unexpected primitive inventory")
    for obj in after["objects"]:
        if obj["name"] in names:
            faces = [f["indices"] for f in obj["mesh"]["faces"]]
            derived = obj["derived"]
            if (not covers_faces(faces, derived["triangles"])
                    or len(derived["triangle_areas"]) != 2 * len(faces)
                    or len(derived["triangle_normals"]) != 2 * len(faces)
                    or len(derived["face_areas"]) != len(faces)
                    or len(derived["face_normals"]) != len(faces)):
                raise LabError("Incomplete primitive geometry")
    return result
