"""Trusted engineering host. Requests select IDs only, never files or scripts."""

from dataclasses import asdict
import os
from pathlib import Path
import shutil
import tempfile

from bridge.contracts import (FixtureID, Limits, LabError, bounded_hash, bounded_json, encode_report,
                              regular_file, reject_links, request_dict)
from bridge.process import bounded_process
from bridge.validation import validate_result
from lab.contracts import read_json, workspace_file, write_json
from lab.runner import check_executable, controlled_environment, validate_probe
from rba.doctrine import load_doctrine

ROOT = Path(__file__).resolve().parents[1]
PINNED_FILES = ("bridge/blender/create_scene.py", "bridge/blender/inspect_scene.py", "bridge/contracts.py",
                "bridge/geometry.py", "bridge/validation.py", "bridge/host.py", "bridge/process.py",
                "bridge/fixtures/rtp_scene001_expected.json", "lab/blender/probe.py")


def verify_scripts():
    pins = read_json(ROOT / "bridge/script_pins.json")
    if set(pins) != set(PINNED_FILES):
        raise LabError("Unrecognized fixed script identities")
    for name, expected in pins.items():
        if bounded_hash(ROOT/name, 512*1024) != expected:
            raise LabError(f"Fixed script integrity mismatch: {name}")
    return pins


def command(binary, script, workspace=None):
    if script not in ("probe", "create", "inspect"):
        raise LabError("Unknown fixed bridge operation")
    relative = {"probe":"lab/blender/probe.py", "create":"bridge/blender/create_scene.py",
                "inspect":"bridge/blender/inspect_scene.py"}[script]
    result = [str(binary),"--background","--factory-startup","--disable-autoexec","--threads","1",
              "--python-exit-code","17","--python",str(ROOT/relative)]
    return result + (["--",str(workspace)] if workspace is not None else [])


def read_config(path):
    data = bounded_json(path, 65536)
    if set(data) != {"schema_version","fixture_root","workspace_root","blender","limits","fixtures"} or data["schema_version"]!=1:
        raise LabError("Invalid trusted host configuration")
    if set(data["fixtures"]) != {f.value for f in FixtureID}:
        raise LabError("Config must identify exactly the two approved synthetic fixtures")
    limits = Limits(**data["limits"]).validate()
    for key in ("fixture_root","workspace_root"):
        root = reject_links(Path(data[key]))
        if not root.is_dir():
            raise LabError("Configured root does not exist")
    for name, item in data["fixtures"].items():
        if set(item) != {"filename","sha256"} or item["filename"] != name+".blend":
            raise LabError("Unapproved input filename")
        if len(item["sha256"])!=64 or any(c not in "0123456789abcdef" for c in item["sha256"]):
            raise LabError("Invalid fixture digest")
    return data, limits


def inspect_fixture(config_path, request):
    requested = request_dict(request)
    load_doctrine(ROOT)
    pins = verify_scripts()
    config, limits = read_config(config_path)
    manifest = read_json(ROOT / "lab/manifest.json")
    binary = check_executable(Path(config["blender"]), manifest)
    fixture = config["fixtures"][requested["fixture_id"]]
    source = regular_file(Path(config["fixture_root"])/fixture["filename"], limits.input_bytes)
    expected = fixture["sha256"]
    if bounded_hash(source, limits.input_bytes)!=expected:
        raise LabError("Approved fixture hash mismatch")
    workspace = Path(tempfile.mkdtemp(prefix="inspection-", dir=config["workspace_root"]))
    copy = workspace_file(workspace,"input.blend")
    audit = {"status":"failed", "request":requested, "workspace":str(workspace), "source_sha256_before":expected,
             "source_path":str(source), "script_pins":pins, "processes":[], "limits":asdict(limits)}
    failure = None
    try:
        # Exclusive, bounded copy. No overwrite of either original or destination.
        with source.open("rb") as src, copy.open("xb") as dst:
            total = 0
            while block := src.read(65536):
                total += len(block)
                if total>limits.input_bytes:
                    raise LabError("Input grew during copy")
                dst.write(block)
        if bounded_hash(copy, limits.input_bytes)!=expected:
            raise LabError("Copy integrity mismatch")
        copy.chmod(0o400)
        audit["copy_readonly_requested"] = True
        env = controlled_environment(workspace)
        def record_process(stage, process):
            record = {k:v for k,v in process.items() if k not in ("stdout","stderr")}
            audit["processes"].append(record)
            for stream in ("stdout","stderr"):
                encoded = process[stream].encode("utf-8")
                if len(encoded)>limits.output_bytes:
                    raise LabError("Decoded log size exceeds output limit")
                name = f"{stage}.{stream}.txt"
                with workspace_file(workspace,name).open("xb") as handle:
                    handle.write(encoded)
                record[stream+"_file"] = name
        probe = bounded_process(command(binary,"probe"), cwd=workspace, env=env,
                                timeout=limits.timeout_seconds, output_limit=limits.output_bytes)
        record_process("probe",probe)
        if probe["returncode"]!=0 or probe["failure"]:
            raise LabError("Bounded Blender probe failed")
        audit["blender"] = validate_probe(probe["stdout"],manifest,stderr=probe["stderr"])
        write_json(workspace_file(workspace,"job.json"), {"request":requested,"limits":asdict(limits),"input_sha256":expected})
        report_path = workspace_file(workspace,"inspection.json")
        process = bounded_process(command(binary,"inspect",workspace), cwd=workspace, env=env,
                                  timeout=limits.timeout_seconds,output_limit=limits.output_bytes,
                                  report_path=report_path, report_limit=limits.report_bytes)
        record_process("inspect",process)
        if process["returncode"]!=0 or process["failure"]:
            raise LabError("Blender inspection failed or exceeded execution bounds")
        result = validate_result(bounded_json(report_path,limits.report_bytes),request,expected,limits)
        if result["pid"]!=process["pid"]:
            raise LabError("Subprocess identity mismatch")
        audit["status"] = "complete"
        lines = ["# Read-only synthetic inspection", f"Fixture: {requested['fixture_id']}",
                 "Observed stored Blender data; topology/bounds derived; roles are naming inference.",
                 "Open boundaries are not automatically defects. No evaluated geometry or real-world qualification."]
        for obj in result["objects"]:
            counts = obj["mesh"]["derived"]["counts"] if obj["mesh"] else "mesh unsupported"
            lines.append(f"- {obj['name']} ({obj['type']}): {counts}; candidate role {obj['classification']['role']}")
        text = "\n\n".join(lines)+"\n"
        if len(text.encode())>limits.report_bytes:
            raise LabError("Human report limit")
        workspace_file(workspace,"inspection.md").write_text(text,encoding="utf-8")
    except Exception as exc:
        failure = str(exc)
    finally:
        try:
            audit["source_sha256_after"] = bounded_hash(source,limits.input_bytes)
            audit["copy_sha256_after"] = bounded_hash(copy,limits.input_bytes)
            if audit["source_sha256_after"]!=expected or audit["copy_sha256_after"]!=expected:
                raise LabError("CRITICAL source/copy integrity discrepancy")
            load_doctrine(ROOT)
            verify_scripts()
        except Exception as exc:
            failure = f"CRITICAL integrity verification: {exc}"
    if failure:
        audit.update(status="failed", error=failure)
    # Keep bounded logs separate; audit and human/machine reports each obey the report cap.
    with workspace_file(workspace,"audit.json").open("xb") as handle:
        handle.write(encode_report(audit,limits.report_bytes))
    if failure:
        exc = LabError(f"{failure}; evidence: {workspace}")
        exc.workspace = workspace
        raise exc
    return workspace, result
