"""Strict typed requests. No authority, paths or executable code in requests."""
from dataclasses import dataclass, asdict
import hashlib
import json
import re
from bridge.contracts import LabError, finite_tree

FIXTURES = ('road001', 'guard001')
OBJECT = 'RBA_LAB_Road_001'
OPERATION = 'set_transverse_span'
LIMITS = {'input_bytes': 16*1024*1024, 'artifact_bytes': 16*1024*1024,
          'workspace_bytes': 96*1024*1024, 'output_bytes': 1024*1024,
          'report_bytes': 2*1024*1024, 'timeout_seconds': 60, 'execution_budget': 1}


def canonical(data):
    finite_tree(data)
    return json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def revision(data):
    return hashlib.sha256(canonical(data)).hexdigest()


def identifier(value):
    if type(value) is not str or not re.fullmatch('[a-f0-9]{32}', value):
        raise LabError('Invalid approval/transaction identity')
    return value


def sha(value):
    if type(value) is not str or not re.fullmatch('[a-f0-9]{64}', value):
        raise LabError('Invalid hash/revision')
    return value


@dataclass(frozen=True)
class MutationRequest:
    approval_id: str
    fixture_id: str
    source_sha256: str
    geometry_revision: str
    object_id: str = OBJECT
    operation: str = OPERATION
    stations: tuple = (4, 5, 6)
    spans_m: tuple = (6.7, 7.2, 6.8)
    schema_version: int = 1

    def checked(self):
        identifier(self.approval_id)
        sha(self.source_sha256)
        sha(self.geometry_revision)
        if (type(self.schema_version) is not int or self.schema_version != 1
                or self.fixture_id not in FIXTURES or self.object_id != OBJECT
                or self.operation != OPERATION or type(self.stations) is not tuple
                or self.stations != (4, 5, 6) or any(type(n) is not int for n in self.stations)
                or type(self.spans_m) is not tuple or self.spans_m != (6.7, 7.2, 6.8)
                or any(type(n) is not float for n in self.spans_m)):
            raise LabError('Denied operation/object/stations/parameters/fixture')
        return self

    def data(self):
        self.checked()
        return json.loads(canonical(asdict(self)))


def parse_request(data):
    if type(data) is not dict or set(data) != set(MutationRequest.__dataclass_fields__):
        raise LabError('Unknown request fields; no save/code/authority/path allowed')
    if type(data['stations']) is not list or type(data['spans_m']) is not list:
        raise LabError('Invalid station/span arrays')
    try:
        return MutationRequest(**{**data, 'stations': tuple(data['stations']),
                                  'spans_m': tuple(data['spans_m'])}).checked()
    except (TypeError, ValueError) as exc:
        raise LabError('Malformed mutation request') from exc
