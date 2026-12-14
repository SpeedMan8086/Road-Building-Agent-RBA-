"""Engineering-only fixed subprocess orchestration; not part of rba.tools."""

import math
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

from lab.contracts import (LabError, digest, load_fixture, read_json, reject_links,
                           workspace_file, write_json)

LAB = Path(__file__).resolve().parent
SCRIPTS = {"probe": LAB / "blender/probe.py", "create": LAB / "blender/create_road.py",
           "verify": LAB / "blender/verify_road.py"}
CHECKS = {"counts", "coordinates", "face_indices_winding", "edge_incidence", "connectivity",
          "normals", "areas", "triangles", "identity_transform", "units", "artifact_identity"}


def validate_probe(stdout, manifest):
    import json
    lines = [line[len("RBA_LAB_PROBE="):] for line in stdout.splitlines() if line.startswith("RBA_LAB_PROBE=")]
    try:
        if len(lines) != 1:
            raise LabError("Missing or ambiguous Blender probe")
        data = json.loads(lines[0])
        if (data["blender_version"] != manifest["blender_version"]
                or data["embedded_python"] != manifest["embedded_python"]
                or data["autoexec_enabled"] is not False):
            raise LabError("Wrong Blender/Python version or unsafe auto-execution")
        if not all(isinstance(data[key], str) and data[key] for key in
                   ("build_hash", "build_date", "build_time", "platform", "architecture", "python_executable")):
            raise LabError("Incomplete Blender probe")
    except (ValueError, KeyError, TypeError) as exc:
        raise LabError(f"Invalid Blender probe: {exc}") from exc
    return data


def check_executable(executable, manifest):
    path = reject_links(executable)
    candidate = manifest["candidates"].get(platform.system())
    if not path.is_file():
        raise LabError("Blender executable is missing")
    if not candidate:
        raise LabError("No reviewed Blender candidate for this platform")
    if digest(path) != candidate["executable_sha256"]:
        raise LabError("Blender executable SHA-256 mismatch; review installation first")
    return path


def controlled_environment(root):
    # No inherited API keys, proxy credentials, PYTHONPATH, BLENDER_* or user config.
    env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "WINDIR", "SystemRoot", "SystemDrive")
           if key in os.environ}
    for key, name in {"HOME": "home", "USERPROFILE": "home", "TMPDIR": "tmp", "TEMP": "tmp", "TMP": "tmp",
                      "BLENDER_USER_CONFIG": "config", "BLENDER_USER_SCRIPTS": "user-scripts",
                      "BLENDER_USER_DATAFILES": "user-data", "XDG_CONFIG_HOME": "xdg-config",
                      "XDG_CACHE_HOME": "xdg-cache"}.items():
        path = root / name
        path.mkdir(exist_ok=True)
        env[key] = str(path)
    env.update(PYTHONNOUSERSITE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    return env


def execute_stage(executable, stage, root, arguments, timeout, environment):
    if stage not in SCRIPTS or type(timeout) not in (int, float) or not math.isfinite(timeout) or not 0 < timeout <= 300:
        raise LabError("Invalid fixed stage or timeout (must be > 0 and <= 300 s)")
    command = [str(executable), "--background", "--factory-startup", "--disable-autoexec", "--threads", "1",
               "--python-exit-code", "17", "--python", str(SCRIPTS[stage])]
    if arguments:
        command += ["--", *arguments]
    record = {"stage": stage, "command": command, "cwd": str(root), "timeout_seconds": timeout,
              "timed_out": False, "returncode": None}
    try:
        process = subprocess.run(command, cwd=root, env=environment, capture_output=True,
                                 text=True, encoding="utf-8", errors="replace", timeout=timeout, check=False)
        stdout, stderr = process.stdout, process.stderr
        record["returncode"] = process.returncode
    except subprocess.TimeoutExpired as exc:
        record["timed_out"] = True
        stdout, stderr = exc.stdout or "", exc.stderr or ""
    except OSError as exc:
        stdout, stderr = "", str(exc)
    for suffix, content in (("stdout", stdout), ("stderr", stderr)):
        if isinstance(content, bytes):
            content = content.decode("utf-8", errors="replace")
        path = workspace_file(root, f"{stage}.{suffix}.txt")
        with path.open("x", encoding="utf-8") as stream:
            stream.write(content)
        record[suffix + "_file"] = path.name
    write_json(workspace_file(root, f"{stage}.process.json"), record)
    return record


def validate_result(data, stage, blend, expected_hash, fixture):
    try:
        if (data["schema_version"] != 1 or data["stage"] != stage or data["status"] not in ("passed", "failed")
                or type(data["pid"]) is not int or data["pid"] <= 0
                or data["blend_path"] != str(blend) or data["blend_sha256"] != expected_hash):
            raise LabError("Invalid result identity")
        if stage == "create":
            if data["status"] != "passed" or data["size_bytes"] != blend.stat().st_size:
                raise LabError("Invalid save result")
        elif stage == "verify":
            if set(data["checks"]) != CHECKS or not all(type(v) is bool for v in data["checks"].values()):
                raise LabError("Incomplete/invalid verification checks")
            failed = [key for key, value in data["checks"].items() if not value]
            if sorted(data["errors"]) != sorted(failed) or (data["status"]=="passed") != (not failed):
                raise LabError("Inconsistent verification status")
            if not failed:
                error = data["max_coordinate_error_m"]
                if (data["counts"] != fixture["expected_counts"] or type(error) not in (int, float)
                        or not math.isfinite(error) or not 0 <= error <= fixture["coordinate_tolerance_m"]
                        or len(data["vertices"]) != 22 or data["faces"] != fixture["expected_faces"]):
                    raise LabError("Inconsistent verification measurements")
        else:
            raise LabError("Unknown result stage")
    except (KeyError, TypeError, AttributeError, OSError) as exc:
        raise LabError("Malformed/missing process result fields") from exc
    return data


def run_lab(executable, output_parent, *, timeout=60, case="nominal"):
    if case not in ("nominal", "coordinate_shift"):
        raise LabError("Only fixed synthetic test cases are permitted")
    if type(timeout) not in (int, float) or not math.isfinite(timeout) or not 0 < timeout <= 300:
        raise LabError("Invalid timeout")
    parent = reject_links(output_parent)
    if not parent.is_dir():
        raise LabError("Output parent must be an existing directory")
    manifest = read_json(LAB / "manifest.json")
    executable = check_executable(executable, manifest)
    fixture_path = LAB / "fixtures/road001.json"
    fixture = load_fixture(fixture_path, manifest["fixture_sha256"])
    root = Path(tempfile.mkdtemp(prefix="rba-eng002-", dir=parent))
    report = {"schema_version": 1, "status": "failed", "case": case, "workspace": str(root),
              "harness_python": platform.python_version(), "harness_executable": sys.executable,
              "os": platform.platform(), "executable_sha256": digest(executable), "processes": [],
              "provenance": manifest["candidates"][platform.system()],
              "source_hashes": {str(path.relative_to(LAB)): digest(path) for path in
                                [*SCRIPTS.values(), LAB/"contracts.py", LAB/"runner.py", LAB/"visuals.py",
                                 LAB/"manifest.json", fixture_path]}}
    failure = None
    try:
        shutil.copyfile(fixture_path, workspace_file(root, "fixture.json"))
        env = controlled_environment(root)

        def run(stage, args):
            record = execute_stage(executable, stage, root, args, timeout, env)
            report["processes"].append(record)
            if record["timed_out"]:
                raise LabError(f"{stage} timed out")
            return record

        probe = run("probe", [])
        if probe["returncode"] != 0:
            raise LabError("Blender probe failed")
        report["blender"] = validate_probe((root/"probe.stdout.txt").read_text(encoding="utf-8"), manifest)
        create = run("create", [str(root), manifest["fixture_sha256"], case])
        if create["returncode"] != 0:
            raise LabError("Blender creation failed")
        blend = workspace_file(root, "road001.blend", existing=True)
        blend_hash = digest(blend)
        created = validate_result(read_json(root/"create.json"), "create", blend, blend_hash, fixture)
        if created["case"] != case:
            raise LabError("Wrong synthetic case")
        verified_process = run("verify", [str(root), manifest["fixture_sha256"], blend_hash])
        verified = validate_result(read_json(root/"verify.json"), "verify", blend, blend_hash, fixture)
        if created["pid"] == verified["pid"]:
            raise LabError("Creation and verification must use independent processes")
        if digest(blend) != blend_hash:
            raise LabError("Persisted artifact changed during verification")
        report["verification"] = verified
        if verified_process["returncode"] != 0 or verified["status"] != "passed":
            raise LabError("Independent Blender verification failed")
        for name in ("top.svg", "top.png", "perspective.svg", "perspective.png"):
            workspace_file(root, name, existing=True)
        report["status"] = "passed"
    except (LabError, OSError, KeyError, ValueError) as exc:
        failure = str(exc)
        report["error"] = failure
    report["artifacts"] = {p.name: {"size_bytes": p.stat().st_size, "sha256": digest(p)}
                           for p in sorted(root.iterdir()) if p.is_file() and not p.is_symlink()}
    write_json(workspace_file(root, "run.json"), report)
    if failure:
        error = LabError(f"{failure}; evidence: {root}")
        error.workspace = root
        raise error
    return report
