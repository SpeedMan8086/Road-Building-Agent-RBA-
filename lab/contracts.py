"""Standard-library contracts shared by the harness and fixed Blender scripts."""

import hashlib
import json
import math
import os
import stat
from pathlib import Path


class LabError(ValueError):
    """A lab operation failed closed; no success may be inferred."""


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_input(info, limit):
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or info.st_size > limit):
        raise LabError("Input is linked, non-regular or oversized")


def open_input(path, limit):
    """Verify the opened file as well as its directory entry."""
    path = reject_links(Path(path).absolute())
    before = path.lstat()
    check_input(before, limit)
    flags = getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    stream = path.open("rb") if not flags else open(
        path, "rb", opener=lambda name, mode: os.open(name, mode | flags))
    try:
        actual = os.fstat(stream.fileno())
        check_input(actual, limit)
        if not os.path.samestat(before, actual):
            raise LabError("Input replaced during open")
        return stream
    except BaseException:
        stream.close()
        raise


def read_json(path, limit=16 * 1024 * 1024):
    def finite(token):
        value = float(token)
        if not math.isfinite(value):
            raise LabError("Floating point overflow")
        return value

    def reject_constant(value):
        raise LabError(f"Non-finite JSON value: {value}")

    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise LabError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    try:
        with open_input(path, limit) as stream:
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise LabError("JSON grew beyond limit")
        result = json.loads(raw.decode("utf-8"), parse_float=finite,
                            parse_constant=reject_constant, object_pairs_hook=unique_keys)

        def bound_depth(value, depth):
            if depth > 64:
                raise LabError("Excessive JSON nesting")
            if isinstance(value, (list, dict)):
                for item in value.values() if isinstance(value, dict) else value:
                    bound_depth(item, depth + 1)

        bound_depth(result, 0)
        return result
    except (OSError, ValueError, RecursionError) as exc:
        raise LabError(f"Invalid/missing JSON: {Path(path).name}: {exc}") from exc


def write_json(path, data):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(data, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def reject_links(path):
    """Reject links in every existing component, including the chosen root.

    This is preflight validation, not race-resistant OS-level containment.
    """
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        raise LabError("Path must be absolute without traversal")
    for part in (path, *path.parents):
        if part.is_symlink() or (hasattr(part, "is_junction") and part.is_junction()):
            raise LabError("Symlink/junction paths are forbidden")
    return path


def workspace_file(root, name, *, existing=False):
    root = reject_links(root)
    if not root.is_dir():
        raise LabError("Workspace must exist")
    if not isinstance(name, str) or not name or Path(name).name != name or name in (".", ".."):
        raise LabError("Output must be a single filename within the workspace")
    if "/" in name or "\\" in name or ":" in name:
        raise LabError("Path escape or alternate stream denied")
    path = reject_links(root / name)
    if existing:
        if not path.is_file():
            raise LabError(f"Missing workspace file: {name}")
    elif path.exists():
        raise LabError(f"Existing output denied: {name}")
    return path


def validate_fixture(data):
    try:
        if set(data) != {"schema_version", "id", "object_name", "units", "coordinate_tolerance_m",
                         "stations", "expected_vertices", "expected_faces", "expected_counts"}:
            raise LabError("Unexpected fixture fields")
        if (data["schema_version"] != 1 or data["id"] != "synthetic-road-001"
                or data["object_name"] != "RBA_LAB_Road_001" or data["units"] != "METERS"
                or data["coordinate_tolerance_m"] != 1e-5):
            raise LabError("Wrong fixture identity, units or tolerance")
        stations = data["stations"]
        vertices = data["expected_vertices"]
        if len(stations) != 11 or len(vertices) != 22:
            raise LabError("Wrong fixture dimensions")
        for rows, width in ((stations, 5), (vertices, 3)):
            for row in rows:
                if len(row) != width or any(type(v) not in (int, float) or not math.isfinite(v) for v in row):
                    raise LabError("Invalid/non-finite fixture values")
        if any(row[3] <= 0 for row in stations):
            raise LabError("Span must be positive")
        if any(a[0] >= b[0] for a, b in zip(stations, stations[1:])):
            raise LabError("Stations must be ordered along X")
        for i, (x, y, z, span, dz) in enumerate(stations):
            for actual, expected in zip(vertices[2*i:2*i+2],
                                        ((x, y+span/2, z+dz/2), (x, y-span/2, z-dz/2))):
                if math.dist(actual, expected) > 1e-12:
                    raise LabError("Expected coordinates disagree with station contract")
        faces = data["expected_faces"]
        if faces != [[2*i, 2*i+1, 2*i+3, 2*i+2] for i in range(10)]:
            raise LabError("Invalid expected winding/indices")
        if data["expected_counts"] != dict(vertices=22, edges=31, quads=10, loop_triangles=20,
                boundary_edges=22, interior_edges=9, connected_components=1, loose_vertices=0, loose_edges=0):
            raise LabError("Invalid expected counts")
    except (KeyError, TypeError, IndexError) as exc:
        raise LabError("Malformed fixture") from exc
    return data


def load_fixture(path, expected_hash):
    if digest(path) != expected_hash:
        raise LabError("Fixture hash mismatch")
    return validate_fixture(read_json(path))
