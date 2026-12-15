"""Private, bounded metadata-only inventory. Never import discovered modules."""
import argparse
import ast
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bridge.contracts import regular_file, reject_links
from lab.contracts import LabError, check_input, open_input

ENTRY = 512 * 1024
REPORT = 4 * 1024 * 1024
PY_FIELDS = {"name": 512, "author": 1024, "doc_url": 2048}
TOML_FIELDS = {"id": 128, "name": 512, "version": 128, "maintainer": 1024,
               "blender_version_min": 128, "blender_version_max": 128, "website": 2048}


def string(value, limit):
    if type(value) is not str or not 0 < len(value.encode("utf-8")) <= limit or "\0" in value:
        raise ValueError("Invalid metadata text")
    return value


def metadata(raw, manifest):
    if manifest:
        info = tomllib.loads(raw.decode("utf-8"))
    else:
        info = {}
        for node in ast.parse(raw.decode("utf-8-sig")).body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "bl_info"
                                                   for t in node.targets):
                info = ast.literal_eval(node.value)
    if type(info) is not dict:
        raise ValueError("Invalid metadata object")
    fields = TOML_FIELDS if manifest else PY_FIELDS
    result = {k: string(info[k], n) for k, n in fields.items()
              if k in info and not (k in ('author', 'doc_url', 'website') and info[k] == '')}
    if manifest:
        for key, count, length in (("license", 16, 256), ("wheels", 64, 512)):
            if key in info:
                items = info[key]
                if type(items) is not list or not 1 <= len(items) <= count:
                    raise ValueError("Invalid metadata list")
                result[key] = [string(item, length) for item in items]
    else:
        for key in ("version", "blender"):
            if key in info:
                parts = info[key]
                if (type(parts) not in (tuple, list) or not 1 <= len(parts) <= 8
                        or any(type(v) is not int or not 0 <= v <= 2147483647 for v in parts)):
                    raise ValueError("Invalid version")
                result[key] = list(parts)
    return result


def snapshot(path):
    try:
        before = reject_links(path).lstat()
        check_input(before, ENTRY)
        regular_file(path, ENTRY)
        with open_input(path, ENTRY) as stream:
            opened = os.fstat(stream.fileno())
            if not os.path.samestat(before, opened):
                raise LabError("Metadata replaced before read")
            raw = stream.read(ENTRY + 1)
            after = reject_links(path).lstat()
            check_input(after, ENTRY)
            if (len(raw) != before.st_size or len(raw) > ENTRY or not os.path.samestat(after, opened)
                    or after.st_mtime_ns != before.st_mtime_ns):
                raise LabError("Metadata changed during read")
            return raw
    except OSError as exc:
        raise LabError("Unreadable metadata entry") from exc


def candidates(root):
    # Reject links before descending even one level. Bound discovery as well as results.
    paths = []
    for i, item in enumerate(root.iterdir()):
        if i >= 1024:
            raise LabError("Too many root entries")
        reject_links(item)
        if getattr(item.lstat(), "st_file_attributes", 0) & 1024:
            raise LabError("Reparse entry")
        if item.is_dir():
            for leaf in ("__init__.py", "blender_manifest.toml"):
                path = reject_links(item / leaf)
                if path.exists():
                    paths.append(path)
        elif item.suffix.lower() == ".py":
            paths.append(item)
        if len(paths) > 256:
            raise LabError("Too many metadata candidates")
    return sorted(paths)


def inventory(roots):
    records = []
    for i, root in enumerate(roots):
        root = reject_links(root)
        if i >= 32 or not root.is_dir():
            raise LabError("Invalid or excessive inventory roots")
        for path in candidates(root):
            if len(records) >= 1024:
                raise LabError("Too many metadata records")
            raw = snapshot(path)
            record = {"local_path": str(path), "module_candidate": path.parent.name if path.name in
                      ("__init__.py", "blender_manifest.toml") else path.stem,
                      "status": "metadata only; never imported", "metadata": {}, "enabled": "unknown",
                      "limitations": "Source, licensing, dependencies and compatibility require review"}
            try:
                record["metadata"] = metadata(raw, path.suffix.lower() == ".toml")
            except (ValueError, SyntaxError, TypeError, RecursionError, OverflowError) as exc:
                record["status"] = "metadata unavailable: " + type(exc).__name__
            records.append(record)
    return {"schema_version": 1, "private_local_inventory": True, "addons": records}


def publish(path, report):
    data = bytearray()
    try:
        for chunk in json.JSONEncoder(allow_nan=False, ensure_ascii=True).iterencode(report):
            if len(chunk) > REPORT - len(data):
                raise LabError("Report exceeds size bound")
            data.extend(chunk.encode("ascii"))
    except (ValueError, TypeError, RecursionError) as exc:
        raise LabError("Invalid or excessive inventory report") from exc
    path = reject_links(path)
    # Hard-link publication is atomic and fails if the target already exists.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            temporary.unlink()
            raise
    try:
        os.link(temporary, reject_links(path))
    finally:
        temporary.unlink()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        publish(args.output, inventory(args.root))
    except (LabError, OSError) as exc:
        parser.error(str(exc))
