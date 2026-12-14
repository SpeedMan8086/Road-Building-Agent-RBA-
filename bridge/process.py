"""Bounded subprocess transport, with process-group cleanup on POSIX."""

import os
from pathlib import Path
import signal
import subprocess
import threading
import time

from lab.contracts import LabError


def cleanup(process):
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
            return "SIGKILL process group"
        except ProcessLookupError:
            return "process group already gone"
    # Best effort for Windows; a Job Object containment boundary is future work.
    taskkill = Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32/taskkill.exe"
    try:
        result = subprocess.run([str(taskkill), "/PID", str(process.pid), "/T", "/F"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        message = f"taskkill tree exit {result.returncode}"
    except (OSError, subprocess.TimeoutExpired):
        message = "taskkill unavailable"
    if process.poll() is None:
        process.kill()
    return message


def bounded_process(command, *, cwd, env, timeout, output_limit, report_path=None, report_limit=None,
                    storage_root=None, storage_limit=None):
    """Internal trusted-host transport; never accepts commands from a tool request."""
    if timeout <= 0 or output_limit <= 0:
        raise LabError("Invalid subprocess bounds")
    kwargs = {"start_new_session": True} if os.name == "posix" else {
        "creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    exceeded, lock = threading.Event(), threading.Lock()
    started = time.monotonic()
    with subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs) as process:
        def drain(name, pipe):
            try:
                while block := pipe.read(4096):
                    with lock:
                        remaining = output_limit - sum(len(b) for b in buffers.values())
                        buffers[name].extend(block[:max(0, remaining)])
                        if len(block) > remaining:
                            exceeded.set()
            finally:
                pipe.close()

        threads = [threading.Thread(target=drain, args=(name, getattr(process, name)), daemon=True)
                   for name in buffers]
        for thread in threads:
            thread.start()
        reason = None
        cleanup_result = "not needed"
        while process.poll() is None:
            if storage_root is not None:
                try:
                    from mutation.storage import check_storage
                    check_storage(storage_root, storage_limit)
                except (LabError, OSError):
                    reason = "storage_limit"
            if reason:
                pass
            elif exceeded.is_set():
                reason = "output_limit"
            elif time.monotonic() - started >= timeout:
                reason = "timeout"
            elif report_path and report_path.exists() and report_path.stat().st_size > report_limit:
                reason = "report_limit"
            if reason:
                cleanup_result = cleanup(process)
                break
            time.sleep(0.01)
        process.wait(timeout=5)
        for thread in threads:
            thread.join(timeout=0.5)
        if any(t.is_alive() for t in threads):
            reason = reason or "descendant_pipe_open"
            cleanup_result = cleanup(process)
            for thread in threads:
                thread.join(timeout=1)
        if storage_root is not None:
            try:
                from mutation.storage import check_storage
                check_storage(storage_root, storage_limit)
            except (LabError, OSError):
                reason = reason or "storage_limit"
        if exceeded.is_set():
            reason = reason or "output_limit"
        if report_path and report_path.exists() and report_path.stat().st_size > report_limit:
            reason = reason or "report_limit"
        return {"command": command, "pid": process.pid, "returncode": process.returncode,
                "failure": reason, "cleanup": cleanup_result,
                "elapsed_seconds": time.monotonic() - started,
                "captured_bytes": sum(len(b) for b in buffers.values()),
                **{key: bytes(value).decode("utf-8", errors="replace") for key, value in buffers.items()}}
