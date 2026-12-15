"""STAB-06 preflight only. No fixture launch, dispatch or policy changes."""
import ctypes as c
import hashlib
import json
import threading
import time
import os
from pathlib import Path
import shutil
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


def preflight():
    """Run once as a disposable process in the private lab layout."""
    root = Path(__file__).resolve().parents[2]
    index = reject_links(root / "private/runtime-final.json")
    script = Path(__file__).parent / "blender/probe.py"
    if (sys.platform != "win32" or digest(sys.executable) != PYTHON
            or digest(script) != PROBE):
        raise LabError("Unreviewed host, tree or probe")
    files = runtime_index(index)
    work = Path(tempfile.mkdtemp(dir=reject_links(root / "engineering_artifacts")))
    # Never load stale caches or user files from a previous launch.
    runtime = work / "runtime"
    for name, expected in files.items():
        src = reject_links(root / "runtime" / name)
        target = runtime / name
        target.parent.mkdir(exist_ok=True, parents=True)
        with src.open("rb") as reader, target.open("xb") as writer:
            shutil.copyfileobj(reader, writer)
        if digest(target) != expected:
            raise LabError("Runtime content changed")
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
    print(json.dumps(dict(EXPECTED, log_sha256=digest(work / "probe.log"), probe_only=True)))


if __name__ == "__main__":
    preflight()
