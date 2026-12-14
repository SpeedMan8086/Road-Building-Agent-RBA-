"""Bounded typed requests and trusted host configuration primitives."""

from dataclasses import asdict, dataclass
from enum import Enum
import hashlib
import json
import math
from pathlib import Path
import stat

from lab.contracts import LabError, read_json, reject_links


class FixtureID(str, Enum):
    ROAD = "road001"
    SCENE = "rtp_scene001"


class InspectionMode(str, Enum):
    STORED = "stored"


@dataclass(frozen=True)
class InspectionRequest:
    fixture_id: FixtureID
    mode: InspectionMode = InspectionMode.STORED


@dataclass(frozen=True)
class Limits:
    input_bytes: int = 16 * 1024 * 1024
    output_bytes: int = 1024 * 1024
    report_bytes: int = 2 * 1024 * 1024
    timeout_seconds: int = 60
    objects: int = 32
    vertices: int = 4096
    faces: int = 4096
    uv_records: int = 16384

    def validate(self):
        for key, value in asdict(self).items():
            if type(value) is not int or not 0 < value <= getattr(Limits(), key):
                raise LabError(f"Invalid host limit: {key}")
        return self


def request_dict(request):
    if (type(request) is not InspectionRequest or type(request.fixture_id) is not FixtureID
            or type(request.mode) is not InspectionMode):
        raise LabError("Only typed allowlisted read-only inspection requests are permitted")
    return {"fixture_id": request.fixture_id.value, "mode": request.mode.value}


def parse_request(data):
    if type(data) is not dict or set(data) != {"fixture_id", "mode"}:
        raise LabError("Invalid request fields; paths, code and mutations are forbidden")
    try:
        return InspectionRequest(FixtureID(data["fixture_id"]), InspectionMode(data["mode"]))
    except (ValueError, TypeError) as exc:
        raise LabError("Unknown fixture or inspection mode") from exc


def regular_file(path, limit):
    path = reject_links(Path(path))
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise LabError("Input is non-regular or oversized")
    except OSError as exc:
        raise LabError("Missing or unreadable input") from exc
    return path


def bounded_hash(path, limit):
    path = regular_file(path, limit)
    result, total = hashlib.sha256(), 0
    with path.open("rb") as stream:
        while block := stream.read(min(limit + 1, 65536)):
            total += len(block)
            if total > limit:
                raise LabError("Input grew beyond limit")
            result.update(block)
    return result.hexdigest()


def bounded_json(path, limit):
    regular_file(path, limit)
    return read_json(path)


def finite_tree(value):
    if type(value) is float and not math.isfinite(value):
        raise LabError("Non-finite result")
    if isinstance(value, dict):
        for item in value.values():
            finite_tree(item)
    elif isinstance(value, list):
        for item in value:
            finite_tree(item)


def encode_report(data, limit):
    finite_tree(data)
    encoded = (json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    if len(encoded) > limit:
        raise LabError("Report size exceeds host limit; no complete result")
    return encoded
