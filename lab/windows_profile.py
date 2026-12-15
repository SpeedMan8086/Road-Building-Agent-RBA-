"""STAB-06 preflight only. No fixture launch, dispatch or policy changes."""
import ctypes as c
import hashlib
import json
import threading
import time
import os
from pathlib import Path
import re
from contextlib import contextmanager
from pathlib import PureWindowsPath
import subprocess
import sys
import tempfile

from lab.contracts import LabError, digest, open_input, reject_links
from lab.runner import validate_probe

EXPECTED = dict(blender_version="5.3.1", embedded_python="3.13.13", platform="Windows",
                architecture="AMD64", build_hash="6dba84d904e6", build_date="2026-12-08",
                build_time="02:50:58", autoexec_enabled=False)
TREE = "d1d15eb34fc590ad9bb03ca96210723831078e4f3d3ba514f6d282a01fd53f14"
PROBE = "633232af7356bb509bd0da9ba6145b1ed061f59dc7b8a7a082a70e8ecf50faf9"
PYTHON = "4d6f5f81a4bca11191c4c7c6b43632694d0a4ce74e068619d8fdc161d469859a"


def runtime_index(path):
    with open_input(path, 1024 * 1024) as stream:
        raw = stream.read(1024 * 1024 + 1)
    if hashlib.sha256(raw).hexdigest() != TREE:
        raise LabError("Unreviewed runtime index")
    return json.loads(raw)


def capture(child, log, timeout):
    """Drain only a fixed amount. The job disallows further descendants."""
    deadline = time.monotonic() + timeout
    done = threading.Event()
    data = bytearray()

    def read():
        while len(data) <= 65536:
            chunk = child.stdout.read1(min(4096, 65537 - len(data)))
            if not chunk:
                break
            data.extend(chunk)
        done.set()

    reader = threading.Thread(target=read, daemon=True)
    try:
        reader.start()
        if not done.wait(timeout):
            raise LabError("Probe timeout or pipe failure")
        if len(data) > 65536:
            raise LabError("Probe excessive output")
        try:
            return child.wait(timeout=max(0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired as exc:
            raise LabError("Probe timeout after pipe close") from exc
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)
        reader.join(timeout=5)
        if reader.is_alive():
            raise LabError("Probe pipe cleanup failed")
        with log.open("xb") as stream:
            stream.write(data[:65536])


def clean_probe(code, combined, embedded):
    if code or len(combined) > 65536:
        raise LabError("Failed or excessive Windows probe")
    for line in combined.splitlines():
        if line and not line.startswith("RBA_LAB_PROBE=") and line not in (
            "Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)", "Blender quit"
        ):
            raise LabError("Unexpected startup diagnostics")
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise LabError("Duplicate probe field")
        return dict(pairs)

    data = validate_probe(combined, EXPECTED)
    for line in combined.splitlines():
        if line.startswith("RBA_LAB_PROBE="):
            json.loads(line.partition("=")[2], object_pairs_hook=unique)
    if data != dict(EXPECTED, python_executable=str(embedded)):
        raise LabError("Unexpected Windows build or Python path")
    return data


def join_job():
    """Disposable helper only. Own a non-inheritable job until this process exits."""
    if sys.platform != "win32" or c.sizeof(c.c_void_p) != 8:
        raise LabError("Requires 64-bit Windows")

    class Limits(c.Structure):
        _fields_ = [("process_time", c.c_int64), ("job_time", c.c_int64),
                    ("flags", c.c_uint32), ("working_min", c.c_size_t),
                    ("working_max", c.c_size_t), ("active", c.c_uint32),
                    ("affinity", c.c_size_t), ("priority", c.c_uint32),
                    ("schedule", c.c_uint32), ("io", c.c_uint64 * 6),
                    ("process_memory", c.c_size_t), ("job_memory", c.c_size_t),
                    ("peak_process", c.c_size_t), ("peak_job", c.c_size_t)]

    if c.sizeof(Limits) != 144:
        raise LabError("Unexpected Job Object ABI")
    api = c.WinDLL("kernel32", use_last_error=True)
    handle = c.c_void_p
    api.CreateJobObjectW.argtypes = (handle, c.c_wchar_p)
    api.CreateJobObjectW.restype = handle
    api.SetInformationJobObject.argtypes = (handle, c.c_int, handle, c.c_uint32)
    api.AssignProcessToJobObject.argtypes = (handle, handle)
    api.CloseHandle.argtypes = (handle,)
    job = api.CreateJobObjectW(None, None)
    if not job:
        raise c.WinError(c.get_last_error())
    # Kill on last close, job memory, active process count and per-process CPU.
    limits = Limits(flags=0x2000 | 0x200 | 8 | 2, active=2,
                    job_memory=4 * 1024**3, process_time=60 * 10**7)
    if not (api.SetInformationJobObject(job, 9, c.byref(limits), c.sizeof(limits))
            and api.AssignProcessToJobObject(job, handle(-1))):
        error = c.get_last_error()
        api.CloseHandle(job)
        raise c.WinError(error)
    return job


SIZES = "f289d3f1353d7343e874b99f11c06abbdf9d215fe914ae0b2af1db4b81a02e99"
TOTAL = 875004391
MAX_FILE = 127372248
PROBE_BYTES = 708


def validate_plan(files, sizes):
    if (type(files) is not dict or type(sizes) is not dict or not 0 < len(files) <= 6514
            or files.keys() != sizes.keys()):
        raise LabError("Invalid runtime inventory")
    seen = set()
    total = 0
    for name, sha in files.items():
        size = sizes[name]
        if (type(name) is not str or not name.isascii() or len(name) > 200
                or name.lower() in seen or type(sha) is not str
                or not re.fullmatch("[a-f0-9]{64}", sha)
                or type(size) is not int or not 0 <= size <= MAX_FILE):
            raise LabError("Invalid file specification")
        for part in name.split("/"):
            if (part in ("", ".", "..") or part.endswith((".", " "))
                    or re.search(r'[\\:*?"<>|\x00-\x1f]', part)
                    or PureWindowsPath(part).is_reserved()):
                raise LabError("Noncanonical runtime path")
        seen.add(name.lower())
        total += size
        if total > TOTAL:
            raise LabError("Runtime exceeds staging budget")
    return total


def copy_verified(source, target, size, sha):
    if type(size) is not int or not 0 <= size <= MAX_FILE:
        raise LabError("Invalid file size")
    with open_input(source, size) as reader:
        before = os.fstat(reader.fileno())
        if before.st_size != size:
            raise LabError("Unexpected runtime input size")
        remaining = size
        result = hashlib.sha256()
        with reject_links(target).open("xb") as writer:
            while remaining:
                block = reader.read(min(remaining, 1024 * 1024))
                if not block:
                    raise LabError("Truncated runtime input")
                result.update(block)
                writer.write(block)
                remaining -= len(block)
            if (reader.read(1) or result.hexdigest() != sha
                    or not os.path.samestat(before, reject_links(source).lstat())):
                raise LabError("Runtime input changed")


@contextmanager
def staging(parent):
    # Failed and interrupted attempts stay private and are never reused.
    area = reject_links(parent / "probe-staging")
    area.mkdir(exist_ok=True)
    if sum(1 for _ in area.iterdir()) >= 3:
        raise LabError("Retained stage limit reached, review required")
    work = Path(tempfile.mkdtemp(dir=area))
    marker = work / "QUARANTINED"
    marker.touch(exist_ok=False)
    yield work
    marker.rename(work / "VERIFIED")


class Custody:
    """Keep Windows handles alive independently of the CRT file descriptor limit."""

    def __enter__(self):
        if sys.platform != "win32":
            raise LabError("Windows custody required")
        api = self.api = c.WinDLL("kernel32", use_last_error=True)
        api.CreateFileW.argtypes = (c.c_wchar_p, c.c_uint32, c.c_uint32, c.c_void_p,
                                    c.c_uint32, c.c_uint32, c.c_void_p)
        api.CreateFileW.restype = c.c_void_p
        api.CloseHandle.argtypes = (c.c_void_p,)
        self.handles = []
        self.folders = set()
        return self

    def __exit__(self, *args):
        for handle in reversed(self.handles):
            self.api.CloseHandle(handle)

    def _hold(self, path, directory):
        # OPEN_EXISTING, no reparse traversal on final component. Directories
        # allow child creation but cannot be renamed. Files share only reads.
        handle = self.api.CreateFileW(str(reject_links(path)), 0x80 if directory else 0x80000000,
                                      3 if directory else 1, None, 3,
                                      0x00200000 | (0x02000000 if directory else 0), None)
        if handle == c.c_void_p(-1).value:
            raise c.WinError(c.get_last_error())
        self.handles.append(handle)
        if path.lstat().st_file_attributes & 0x400:
            raise LabError("Reparse point in staged runtime")

    def directory(self, path):
        if path not in self.folders:
            self._hold(path, True)
            if not path.is_dir():
                raise LabError("Invalid stage directory")
            self.folders.add(path)

    def file(self, path, size, sha):
        self._hold(path, False)
        with open_input(path, size) as stream:
            if (os.fstat(stream.fileno()).st_size != size
                    or hashlib.file_digest(stream, "sha256").hexdigest() != sha):
                raise LabError("Staged bytes changed")


def preflight():
    root = Path(__file__).resolve().parents[2]
    if sys.platform != "win32" or digest(sys.executable) != PYTHON:
        raise LabError("Unreviewed host")
    files = runtime_index(root / "private/runtime-final.json")
    with open_input(root / "private/runtime-sizes.json", 512 * 1024) as stream:
        raw = stream.read(512 * 1024 + 1)
    if hashlib.sha256(raw).hexdigest() != SIZES:
        raise LabError("Unreviewed size index")
    sizes = json.loads(raw)
    if validate_plan(files, sizes) != TOTAL or len(files) != 6514:
        raise LabError("Incomplete runtime")
    job = join_job()
    parent = reject_links(root / "engineering_artifacts")
    with staging(parent) as work, Custody() as custody:
        for folder in (root, parent, work.parent, work):
            custody.directory(folder)
        runtime = work / "runtime"
        runtime.mkdir()
        custody.directory(runtime)
        script = work / "probe.py"
        copy_verified(Path(__file__).parent / "blender/probe.py", script, PROBE_BYTES, PROBE)
        custody.file(script, PROBE_BYTES, PROBE)
        for name, sha in files.items():
            target = runtime / name
            folder = runtime
            for part in name.split("/")[:-1]:
                folder /= part
                if folder not in custody.folders:
                    folder.mkdir()
                    custody.directory(folder)
            copy_verified(root / "runtime" / name, target, sizes[name], sha)
            custody.file(target, sizes[name], sha)
        if {p.relative_to(runtime).as_posix() for p in runtime.rglob("*") if not p.is_dir()} != set(files):
            raise LabError("Unexpected staged runtime entries")
        result = launch_probe(work, runtime, script)
    print(json.dumps(result))


def launch_probe(work, runtime, script):
    env = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR", "SYSTEMDRIVE")}
    env.update(PATH=str(runtime) + ";" + env["SYSTEMROOT"] + "\\System32",
               PYTHONNOUSERSITE="1", OMP_NUM_THREADS="1")
    for key in ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "TMPDIR",
                "BLENDER_USER_CONFIG", "BLENDER_USER_SCRIPTS", "BLENDER_USER_DATAFILES",
                "BLENDER_USER_EXTENSIONS"):
        (work / key).mkdir()
        env[key] = str(work / key)
    job = join_job()
    command = [str(runtime / "blender.exe"), "--background", "--factory-startup",
               "--disable-autoexec", "--offline-mode", "--threads", "1",
               "--python-exit-code", "17", "--python", str(script)]
    with subprocess.Popen(command, cwd=work, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          creationflags=subprocess.CREATE_NO_WINDOW) as child:
        code = capture(child, work / "probe.log", 60)
    with (work / "probe.log").open("rb") as log:
        output = log.read(65537).decode("utf-8")
    clean_probe(code, output, runtime / "5.3/python/bin/python.exe")
    return dict(EXPECTED, log_sha256=digest(work / "probe.log"), probe_only=True)


if __name__ == "__main__":
    preflight()
