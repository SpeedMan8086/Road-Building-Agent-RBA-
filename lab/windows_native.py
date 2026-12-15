"""Reviewed-input ENG-002 candidate only. No public dispatcher or automatic launch."""
from contextlib import contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

from lab import windows_profile as win
from lab.contracts import (LabError, digest, load_fixture, open_input, read_json,
                           reject_links, workspace_file, write_json)
from lab.runner import validate_result

HERE = Path(__file__).absolute().parent
FIXTURE = "696f82efa8f15f4b1f3d11e964421b3fa38bbd7ae58602a5d366e3ce80ee8a50"
INPUTS = {
    "fixtures/road001.json": FIXTURE,
    "__init__.py": "806006aae7f542d3125e2f69fc330ea1ef513c256d9296bbfd6c451afcbc44e7",
    "contracts.py": "57bb2a2679dff90580e734bdbacdb7122bd31a1b5ac92ae324a8a5b4a5a84522",
    "visuals.py": "9497a2792c52e90a7acbdae9a188976b98b7a1e56493843015178e2f19151d65",
    "blender/create_road.py": "f2e0ef0ab1b453c8b101319dbb6b13befd28748846a70490679e69f8c931316b",
    "blender/verify_road.py": "9a15382393e28ffc60fbc859e76bf0b8328905eca720ef6ab8f101eec3783fb3",
}
ROOTS = ("HOME", "USERPROFILE", "LOCALAPPDATA", "APPDATA", "TEMP", "TMP", "TMPDIR",
         "BLENDER_USER_CONFIG", "BLENDER_USER_SCRIPTS", "BLENDER_USER_DATAFILES",
         "BLENDER_USER_EXTENSIONS", "XDG_CACHE_HOME", "BLENDER_USER_RESOURCES")
CASES = ("nominal", "coordinate_shift")
VIEWS = {"top.png", "top.svg", "perspective.png", "perspective.svg"}
LIMIT = 16 * 1024**2


def environment(work, runtime):
    env = {key: os.environ[key] for key in ("SYSTEMROOT", "SYSTEMDRIVE", "WINDIR")
           if key in os.environ}
    env.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1",
               PATH=str(runtime) + ";" + env.get("SYSTEMROOT", "") + "\\System32")
    for key in ROOTS:
        path = reject_links(work / key)
        path.mkdir()
        env[key] = str(path)
    return env


def command(work, stage, token):
    if not ((stage == "create" and token in CASES) or
            (stage == "verify" and re.fullmatch("[0-9a-f]{64}", token))):
        raise LabError("Unknown ENG-002 request")
    base = work.parent
    return [str(base / "runtime/blender.exe"), "--background", "--factory-startup",
            "--disable-autoexec", "--offline-mode", "--threads", "1",
            "--python-exit-code", "17", "--python",
            str(base / "fixed/lab/blender" / (stage + "_road.py")), "--",
            str(work), FIXTURE, token]


def validate_transcript(work, stage, output):
    """Exact observed Blender 5.3.1 Windows transcript, except read time and stage path."""
    if (work.name not in CASES or stage not in ("create", "verify")
            or type(output) is not str or len(output.encode("utf-8")) > 65536):
        raise LabError("Unexpected output context")
    banner = "Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)"
    end = f"{banner}\n\nBlender quit\n"
    if stage == "create":
        expected = 'Info: Saved as "road001.blend"\r\n' + end
    else:
        time, _, output = output.partition(" ")
        if not re.fullmatch(r"00:[0-5][0-9]\.[0-9]{3}", time):
            raise LabError("Missing or invalid Blender read time")
        expected = f' blend            | Read blend: "{work / "road001.blend"}"\n'
        if work.name == "coordinate_shift":
            script = work.parent / "fixed/lab/blender/verify_road.py"
            traceback = [
                "Traceback (most recent call last):",
                f'  File "{script}", line 106, in <module>',
                "    main()",
                "    ~~~~^^",
                f'  File "{script}", line 103, in main',
                '    raise ValueError("Synthetic road validation failed: " + ", ".join(errors))',
                "ValueError: Synthetic road validation failed: coordinates",
            ]
            expected += "\r\n".join(traceback) + "\r\n\n"
            expected += f"Error: script failed, file: '{script}', exiting.\n"
        expected += end
    if output != expected:
        raise LabError("Unexpected native Blender transcript")


def diagnostics(work, stage, code, errors, output):
    validate_transcript(work, stage, output)
    refusal = work.name == "coordinate_shift" and stage == "verify"
    if (type(code) is not int or code != (17 if refusal else 0)
            or errors != (["coordinates"] if refusal else [])):
        raise LabError("Process and measured failure disagree")


def inventory(root, maximum=256 * 1024**2):
    result = {}
    total = 0
    for folder, dirs, files in os.walk(reject_links(root), onerror=_fail):
        for name in dirs:
            reject_links(Path(folder) / name)
        for name in files:
            path = Path(folder) / name
            with open_input(path, min(maximum - total, LIMIT)) as stream:
                total += os.fstat(stream.fileno()).st_size
                result[path.relative_to(root).as_posix()] = hashlib.file_digest(
                    stream, "sha256").hexdigest()
    return result


def _fail(exc):
    raise exc


def run_process(work, stage, token):
    home = work / stage
    home.mkdir()
    env = environment(home, work.parent / "runtime")
    log = workspace_file(work, stage + ".log")
    with subprocess.Popen(command(work, stage, token), cwd=home, env=env,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW) as child:
        code = win.capture(child, log, 60)
    with open_input(log, 65536) as stream:
        return child.pid, code, stream.read(65537).decode("utf-8")


def check_measurements(report, fixture, case):
    if report["counts"] != fixture["expected_counts"] or report["faces"] != fixture["expected_faces"]:
        raise LabError("Unexpected topology")
    points = report["vertices"]
    expected = fixture["expected_vertices"]
    if len(points) != 22:
        raise LabError("Unexpected vertex count")
    for i, (point, target) in enumerate(zip(points, expected, strict=True)):
        target = list(target)
        if i == 0 and case == "coordinate_shift":
            target[2] += 0.01
        if not math.dist(point, target) <= fixture["coordinate_tolerance_m"]:
            raise LabError("Unexpected vertex displacement")
    maximum = max(math.dist(p, q) for p, q in zip(points, expected))
    if not math.isclose(maximum, report["max_coordinate_error_m"], abs_tol=1e-10):
        raise LabError("Wrong measured error")


def one_case(base, case, custody):
    if case not in CASES:
        raise LabError("Unapproved fixture")
    work = reject_links(base / case)
    work.mkdir()
    custody.directory(work)
    source = base / "fixed/lab/fixtures/road001.json"
    target = work / "fixture.json"
    win.copy_verified(source, target, source.stat().st_size, FIXTURE)
    custody.file(target, target.stat().st_size, FIXTURE)
    fixture = load_fixture(target, FIXTURE)
    sentinel = work / "protected.txt"
    with sentinel.open("xb") as stream:
        stream.write(b"STAB06 synthetic sentinel\n")
    before = inventory(work)
    custody.file(sentinel, sentinel.stat().st_size, before["protected.txt"])
    pid, code, log = run_process(work, "create", case)
    diagnostics(work, "create", code, [], log)
    created = inventory(work)
    blend = workspace_file(work, "road001.blend", existing=True)
    sha = created["road001.blend"]
    custody.file(blend, blend.stat().st_size, sha)
    record = validate_result(read_json(work / "create.json"), "create", blend, sha, fixture)
    if record["case"] != case or pid != record["pid"] or not before.items() <= created.items():
        raise LabError("Creator mismatch")
    if any(name.startswith("verify/") or name in VIEWS | {"verify.json"} for name in created):
        raise LabError("Premature verification output")
    other, rc, output = run_process(work, "verify", sha)
    final = inventory(work)
    if not created.items() <= final.items() or other == pid:
        raise LabError("Changed creator artifacts or reused PID")
    report = validate_result(read_json(work / "verify.json"), "verify", blend, sha, fixture)
    if report["pid"] != other:
        raise LabError("Verifier mismatch")
    diagnostics(work, "verify", rc, report["errors"], output)
    check_measurements(report, fixture, case)
    wanted = {"fixture.json", "protected.txt", "create.json", "verify.json",
              "create.log", "verify.log", "road001.blend", "create", "verify"}
    if case == "nominal":
        wanted |= VIEWS
        for name in VIEWS:
            if not workspace_file(work, name, existing=True).stat().st_size:
                raise LabError("Empty projection")
    if {p.name for p in work.iterdir()} != wanted:
        raise LabError("Unexpected outputs")
    return dict(case=case, creator=pid, verifier=other, exit_code=rc,
                artifacts=final, maximum_error=report["max_coordinate_error_m"])


@contextmanager
def _stage(profile):
    if profile not in ("native", "inspection", "primitive"):
        raise LabError("Unknown Windows profile")
    checkout = {"native":"source", "inspection":"integrated", "primitive":"primitive-launch"}[profile]
    inputs = INPUTS
    if profile == "primitive":
        # Same retained-stage ceiling. Never grant a new pool to another fixture.
        profile = "inspection"
        inputs = {name: INPUTS[name] for name in ("__init__.py", "contracts.py")}
    root = reject_links(HERE.parents[1])
    if (not sys.flags.isolated or not sys.flags.no_site or not sys.flags.dont_write_bytecode
            or sys.platform != "win32" or digest(sys.executable) != win.PYTHON
            or root.parts[-2:] != ("RBA_LAB", "STAB06") or HERE != root / checkout / "lab"
            or root.resolve() != root or Path.cwd() != root / checkout):
        raise LabError("Wrong Windows lab")
    files = win.runtime_index(root / "private/runtime-final.json")
    with open_input(root / "private/runtime-sizes.json", 512 * 1024) as stream:
        raw = stream.read(512 * 1024 + 1)
    if hashlib.sha256(raw).hexdigest() != win.SIZES:
        raise LabError("Wrong size manifest")
    sizes = json.loads(raw)
    if win.validate_plan(files, sizes) != win.TOTAL or len(files) != 6514:
        raise LabError("Incomplete runtime")
    job = win.join_job()
    area = reject_links(root / "engineering_artifacts" / profile)
    area.mkdir(exist_ok=True)
    with win.staging(area) as base, win.Custody() as custody:
        for folder in (root, area.parent, area, base.parent, base):
            custody.directory(folder)
        runtime = base / "runtime"
        fixed = base / "fixed/lab"
        for folder in (runtime, fixed.parent, fixed):
            folder.mkdir()
            custody.directory(folder)
        for src, dest, pins in ((root / "runtime", runtime, files), (HERE, fixed, inputs)):
            for name, sha in pins.items():
                path = dest / name
                folder = dest
                for part in name.split("/")[:-1]:
                    folder /= part
                    if folder not in custody.folders:
                        folder.mkdir()
                        custody.directory(folder)
                size = sizes[name] if dest == runtime else (src / name).stat().st_size
                win.copy_verified(src / name, path, size, sha)
                custody.file(path, size, sha)
        if {p.relative_to(runtime).as_posix() for p in runtime.rglob("*") if not p.is_dir()} != set(files):
            raise LabError("Unexpected runtime entries")
        script = base / "probe.py"
        win.copy_verified(HERE / "blender/probe.py", script, win.PROBE_BYTES, win.PROBE)
        custody.file(script, win.PROBE_BYTES, win.PROBE)
        probe = win.launch_probe(base, runtime, script)
        if inventory(fixed) != inputs:
            raise LabError("Unexpected staged code")
        yield base, custody, probe
        if inventory(fixed) != inputs:
            raise LabError("Changed staged code")


def reviewed_pair():
    """Manual engineering entry only, after exact profile review. No arguments."""
    with _stage("native") as (base, custody, probe):
        fixed = base / "fixed/lab"
        results = []
        for case in CASES:
            results.append(one_case(base, case, custody))
            for name, sha in INPUTS.items():
                if digest(fixed / name) != sha:
                    raise LabError("Changed fixed input")
            for result in results:
                if inventory(base / result["case"]) != result["artifacts"]:
                    raise LabError("Case changed after verification")
        write_json(workspace_file(base, "native.json"), dict(probe=probe, cases=results))
    return base
