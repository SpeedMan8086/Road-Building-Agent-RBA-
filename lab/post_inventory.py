"""Offline post-run comparison extracted from the independent r04 checks.

The caller supplies independently authenticated expectations and a complete,
stable census including empty directories. This module never opens a path,
loads cache code, signs a receipt or grants execution authority.
"""
from pathlib import PurePosixPath
import re
import struct

from bridge.contracts import LabError


def _require(ok):
    if not ok:
        raise LabError("Unbound post-run evidence")


def _name(name):
    _require(type(name) is str and name and not name.startswith("/")
             and not any(c in name for c in "\\:\0"))
    for part in name.split("/"):
        _require(part and part == part.rstrip(". ") and part not in (".", ".."))


def inventory(files, directories, observed):
    """Compare root-relative rows. None denotes a directory, never a zero-byte file."""
    _require(type(files) is dict and files and type(directories) is set
             and type(observed) is dict)
    expected = {}
    for name in directories:
        _name(name)
        expected[name] = None
    for name, digest in files.items():
        _name(name)
        _require(name not in expected and type(digest) is str
                 and re.fullmatch("[a-f0-9]{64}", digest))
        expected[name] = digest
    _require(len(expected) == len({n.casefold() for n in expected}))
    for name in expected:
        parent = PurePosixPath(name).parent
        _require(str(parent) == "." or str(parent) in directories)
    _require(expected.keys() == observed.keys())
    for name, digest in observed.items():
        _name(name)
        _require(type(digest) is type(expected[name]) and digest == expected[name])


def _header(stamp, size):
    _require(type(stamp) is int and stamp >= 0 and type(size) is int
             and 0 <= size <= 0xffffffff)
    return struct.pack("<4sIII", bytes.fromhex("f30d0d0a"), 0,
                       (stamp // 1_000_000_000) & 0xffffffff, size)


def cache_pair(name, sources, previous, current, old, new):
    """Use a pinned source map of (prior mtime ns, current mtime ns, bytes).

    Previous bytes must already be authenticated. Same-build consistency only.
    """
    _name(name)
    p = PurePosixPath(name)
    suffix = ".cpython-313.pyc"
    _require(p.parent.name == "__pycache__" and p.name.endswith(suffix)
             and len(p.name) > len(suffix))
    src = (p.parent.parent / (p.name[:-len(suffix)] + ".py")).as_posix()
    _require(type(sources) is dict and src in sources)
    row = sources[src]
    _require(type(row) is tuple and len(row) == 3)
    for stage in old, new:
        _require(type(stage) is str and re.fullmatch("tmp[a-z0-9_]{8}", stage))
    _require(old != new and type(previous) is bytes and type(current) is bytes
             and 16 < len(previous) == len(current) <= 16 * 1024**2)
    _require(previous[:16] == _header(row[0], row[2]))
    body = previous[16:]
    for sep in (b"\\", b"/"):
        suffix = sep + b"runtime" + sep
        body = body.replace(sep + old.encode("ascii") + suffix,
                            sep + new.encode("ascii") + suffix)
    _require(current == _header(row[1], row[2]) + body)
