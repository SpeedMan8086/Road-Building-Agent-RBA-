"""Windows-only runtime census. Source exceptions never authorize stage entries."""
from contextlib import contextmanager
import ctypes as c
import hashlib
import json
import os
from pathlib import PurePosixPath
import stat
import struct

from lab import windows_profile as win
from lab.contracts import LabError, reject_links


# Previously measured relative path records, never additional copy inputs.
SOURCE = dict(
    files=6790, directories=1020, bytes=882917524, streams=5,
    content="1957f57c5ef8fd0b32a05be2693c53247eea3f8419520f5f3cd8d879861c322b",
    extra_files="b70d3a50093d3dc4da4c7766fffab81c2f8f82655941596823ecbb11e73c03ee",
    extra_dirs="718a15d82b0fe106a74408a3c5fdcfeb3246dd868dc37b12df2a020048923504",
    extra_metadata="ff153765a9c8a371a543d038cd9192f5e2d33477ffa8107007d3fc78c9f16f61",
    hosts="df12a2ea36aec5cd98c597d72b3842f9d3f69fc6fc2ed292f9fec8521085ee90",
    zone=["b2b862b6941a9a7d5f3561d79829f2e0ca4b2e948a236ac7de9aa20edcb61d18"] * 5,
)


def require(ok):
    if not ok:
        raise LabError("Runtime census refused")


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def metadata(path):
    st = path.lstat()
    return [st.st_dev, st.st_ino, st.st_birthtime_ns, st.st_mtime_ns,
            st.st_size, st.st_file_attributes, st.st_nlink, st.st_mode]


def query(api, handle, kind, size):
    func = api.GetFileInformationByHandleEx
    func.argtypes = (c.c_void_p, c.c_int, c.c_void_p, c.c_uint32)
    buf = c.create_string_buffer(size)
    if not func(handle, kind, buf, size):
        raise c.WinError(c.get_last_error())
    return buf.raw


def streams(api, handle, folder):
    try:
        raw = query(api, handle, 7, 65536)  # FileStreamInfo
    except OSError as exc:
        if folder and exc.winerror == 38:  # ERROR_HANDLE_EOF, no directory streams
            return []
        raise
    offset = 0
    result = []
    defaults = 0
    while True:
        require(offset + 24 <= len(raw))
        step, length, size = struct.unpack_from("<IIq", raw, offset)
        end = offset + 24 + length
        require(end <= len(raw) and length % 2 == 0)
        name = raw[offset + 24:end].decode("utf-16-le")
        if name == "::$DATA":
            defaults += 1
        elif name:
            result.append((name, size))
        else:
            require(folder and not step and not offset and not size)
        if not step:
            require(defaults <= 1 if folder else defaults == 1)
            return result
        require(step % 8 == 0 and offset + step >= end)
        offset += step


def read_file(api, handle, size):
    read = api.ReadFile
    read.argtypes = (c.c_void_p, c.c_void_p, c.c_uint32, c.POINTER(c.c_uint32), c.c_void_p)
    count = c.c_uint32()
    buf = c.create_string_buffer(min(size+1, 1024**2))
    result = hashlib.sha256()
    while True:
        if not read(handle, buf, min(size+1, len(buf)), c.byref(count), None):
            raise c.WinError(c.get_last_error())
        if not count.value:
            require(size == 0)
            return result.hexdigest()
        require(count.value <= size)
        result.update(buf.raw[:count.value])
        size -= count.value


def collect(root, files, sizes, held, *, source):
    """Hold every object through the final identity and directory comparison."""
    require(files.keys() == sizes.keys())
    expected = {p.as_posix() for name in files for p in PurePosixPath(name).parents
                if p.as_posix() != "."}
    todo = [reject_links(root)]
    ids, spelling = set(), set()
    observed, dirs, hosts, extra, records, children = {}, {}, {}, {}, {}, {}
    zones = []
    total = 0
    while todo:
        path = todo.pop()
        name = path.relative_to(root).as_posix()
        row = metadata(path)
        dev, ino, _, _, size, flags, links, mode = row
        folder = stat.S_ISDIR(mode)
        require(not flags & 0x400 and (folder or (stat.S_ISREG(mode) and links == 1)))
        require((dev, ino) not in ids and name.casefold() not in spelling)
        if path == root:
            require(folder)
        else:
            require(path.name.rstrip(" .") == path.name and ":" not in path.name)
        ids.add((dev, ino))
        spelling.add(name.casefold())
        # No follow, no sharing for delete/write. Close with the custody scope.
        handle = held.api.CreateFileW(str(path), 0x81 if folder else 0x80000000,
                                     1, None, 3, 0x02200000, None)
        if handle == c.c_void_p(-1).value:
            raise c.WinError(c.get_last_error())
        held.handles.append(handle)
        identity = query(held.api, handle, 18, 24)  # FileIdInfo
        require(int.from_bytes(identity[:8], "little") == dev
                and int.from_bytes(identity[8:], "little") == ino)
        ads = streams(held.api, handle, folder)
        records[path] = row, handle, folder, ads
        if ads:
            require(source and not folder and name in files and len(hosts) < 5
                    and len(ads) == 1 and ads[0][0] == ":Zone.Identifier:$DATA"
                    and 0 <= ads[0][1] <= 98)
            zone = held.api.CreateFileW(str(path) + ":Zone.Identifier", 0x80000000,
                                        1, None, 3, 0x00200000, None)
            if zone == c.c_void_p(-1).value:
                raise c.WinError(c.get_last_error())
            held.handles.append(zone)
            hosts[name] = row
            zones.append(read_file(held.api, zone, ads[0][1]))
        if folder:
            if path != root:
                require(name in expected or source)
                dirs[name] = row
            children[path] = set()
            with os.scandir(path) as entries:
                for child in entries:
                    require(len(records) + len(todo) < 1 + 6790 + 1020 and child.name not in children[path])
                    children[path].add(child.name)
                    todo.append(path / child.name)
        else:
            require((name in files and size == sizes[name]) or (source and name not in files))
            total += size
            require(total <= 882917524 and size <= win.MAX_FILE)
            value = read_file(held.api, handle, size)
            observed[name] = value
            if name in files:
                require(value == files[name])
            else:
                extra[name] = [row, value]
    require(files.keys() <= observed.keys() and expected <= dirs.keys())
    for path, names in children.items():
        require(names == set(os.listdir(path)))
    for path, (old, handle, folder, ads) in records.items():
        require(old == metadata(path) and streams(held.api, handle, folder) == ads)
    other = {n:v for n,v in dirs.items() if n not in expected}
    return dict(files=len(observed), directories=len(dirs), bytes=total, streams=len(hosts),
                content=fingerprint(observed), hosts=fingerprint(hosts), zone=sorted(zones),
                extra_files=fingerprint({n:v[1] for n,v in extra.items()}),
                extra_dirs=fingerprint(sorted(other)), extra_metadata=fingerprint([extra,other]))


@contextmanager
def source(root, files, sizes):
    with win.Custody() as held:
        measured = collect(root, files, sizes, held, source=True)
        require(measured == SOURCE)
        yield measured


def staged(root, files, sizes):
    # Existing supervisor custody remains in force after this stricter pass.
    with win.Custody() as held:
        return collect(root, files, sizes, held, source=False)
