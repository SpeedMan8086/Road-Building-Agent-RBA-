"""Review-only ENG-005 touge001 job and receipt checks. No launch or authority."""
import math

from bridge.contracts import LabError
from bridge.geometry import covers_faces, topology
from construction.contracts import parse_request, ConstructionRequest
from construction.validation import named, qualify_source, validate
from lab import windows_primitives as primitive
from mutation.contracts import revision, sha


def decode(job):
    if type(job) is not dict or set(job) != {"request", "input_sha256"}:
        raise LabError("Unexpected touge job")
    request = parse_request(job["request"])
    if request.plan_id != "touge001" or request.source_sha256 != sha(job["input_sha256"]):
        raise LabError("Wrong touge plan or input")
    return request


def _road(snapshot):
    try:
        _check_road(named(snapshot)["Protected_Road"])
    except (KeyError, TypeError, IndexError, AttributeError, OverflowError) as exc:
        raise LabError("Malformed touge road snapshot") from exc


def _number(value):
    return type(value) in (float, int) and math.isfinite(value)


def _vector(value):
    return type(value) is list and len(value) == 3 and all(map(_number, value))


def _measurements(mesh, derived):
    vertices = mesh["vertices"]
    if not all(_vector(v["co"]) for v in vertices):
        raise LabError("Malformed road position")
    for kind in ("face", "triangle"):
        areas = derived[kind + "_areas"]
        normals = derived[kind + "_normals"]
        if (type(areas) is not list or type(normals) is not list
                or not all(_number(a) and a > 1e-10 for a in areas)
                or not all(_vector(v) and v[2] > 0 for v in normals)):
            raise LabError("Malformed road measurements")
    counts = derived["topology"]["counts"]
    expected = topology(len(vertices), [e["indices"] for e in mesh["edges"]],
                        [f["indices"] for f in mesh["faces"]])["counts"]
    if (type(counts) is not dict or any(type(n) is not int for n in counts.values())
            or counts != expected):
        raise LabError("Unbound road counts")


def _check_road(obj):
    props = obj["properties"]
    mesh = obj["mesh"]
    if (props.get("hide_render") is not False or props.get("hide_viewport") is not False
            or props.get("visible_camera") is not True or obj["modifiers"] != []
            or obj["materials"] != [] or mesh["uv"] != []):
        raise LabError("Unexpected road visibility or append attributes")
    matrix = obj["world_matrix"]
    if (mesh["name"] != "Protected_Road_Mesh" or type(matrix) is not list
            or len(matrix) != 4 or any(type(row) is not list or len(row) != 4 for row in matrix)
            or any(type(x) not in (float, int) or x != int(i == j)
                   for i, row in enumerate(matrix) for j, x in enumerate(row))):
        raise LabError("Wrong touge road mesh or transform")
    # Stored edit visibility is separate from camera and viewport visibility.
    for group in ("vertices", "edges", "faces"):
        if any(item["properties"].get("hide") is not False for item in mesh[group]):
            raise LabError("Hidden or unverified road element")
    for edge in mesh["edges"]:
        pair = edge["indices"]
        if type(pair) is not list or len(pair) != 2 or any(type(i) is not int for i in pair):
            raise LabError("Invalid road edge indices")
    faces = [f["indices"] for f in mesh["faces"]]
    expected = {tuple(sorted((a, b))) for face in faces
                for a, b in zip(face, face[1:] + face[:1])}
    edges = [tuple(sorted(e["indices"])) for e in mesh["edges"]]
    d = obj["derived"]
    if (len(edges) != len(expected) or set(edges) != expected
            or not covers_faces(faces, d["triangles"])
            or any(len(d[key]) != len(faces) * multiplier
                   for key, multiplier in (("face_areas", 1), ("face_normals", 1),
                                           ("triangle_areas", 2), ("triangle_normals", 2)))):
        raise LabError("Incomplete touge topology")
    _measurements(mesh, d)


def source(snapshot, report, pid, digest):
    _road(snapshot)
    return primitive.source(snapshot, report, pid, digest)


def candidate(before, after, request, report, pids, source_digest, candidate_digest):
    if (type(pids) is not dict or tuple(pids) != primitive.STEPS
            or any(type(p) is not int or p <= 0 for p in pids.values())
            or len(set(pids.values())) != 4):
        raise LabError("Missing or reused touge process")
    if (type(request) is not ConstructionRequest or request.geometry_revision != revision(before)
            or sha(candidate_digest) == sha(source_digest)):
        raise LabError("Unbound touge request")
    decode(dict(request=request.data(), input_sha256=source_digest))
    for snapshot in (before, after):
        _road(snapshot)
        primitive._materials(snapshot)
    qualify_source(before)
    result = validate(before, after, request)
    primitive._check(report, result, pids["candidate"], candidate_digest)
    metrics = result["metrics"]
    if tuple(metrics[k] for k in ("stations", "vertices", "edges", "quads", "triangles")) != (
            122, 244, 364, 121, 242):
        raise LabError("Unexpected touge001 sampling")
    return result


def match_checkpoint(store, transaction, job, checkpoint_digest):
    """Host check only. Caller must hold the input and enforce single dispatch."""
    request = decode(job)
    tx = store.active(transaction)
    evidence = tx["evidence"]
    if (tx["state"] != "executing" or tx["id"] != transaction
            or revision(tx["request"]) != revision(request.data())
            or request.source_sha256 != sha(checkpoint_digest)
            or evidence.get("source_sha256") != checkpoint_digest
            or evidence.get("checkpoint_sha256") != checkpoint_digest):
        raise LabError("Unbound touge checkpoint")
    return request
