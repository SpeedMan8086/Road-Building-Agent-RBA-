"""Explicit real Blender integration qualification. Never silently skips."""

import argparse
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.contracts import LabError, read_json, workspace_file, write_json
from lab.runner import run_lab
from rba.doctrine import DoctrineError, load_doctrine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", type=Path, required=True)
    parser.add_argument("--output-parent", type=Path, default=Path(tempfile.gettempdir()))
    args = parser.parse_args()
    try:
        load_doctrine(ROOT)
        good = run_lab(args.blender, args.output_parent)
        try:
            bad = run_lab(args.blender, args.output_parent, case="coordinate_shift")
        except LabError as exc:
            if not hasattr(exc, "workspace"):
                raise
            bad = read_json(exc.workspace / "run.json")
        else:
            raise LabError(f"Corrupted geometry falsely passed: {bad['workspace']}")
        if (bad["status"] != "failed" or bad.get("verification", {}).get("errors") != ["coordinates"]
                or bad["processes"][-1]["returncode"] != 17
                or bad["verification"]["max_coordinate_error_m"] < 0.009):
            raise LabError("Negative case did not fail for the intended coordinate corruption")
        load_doctrine(ROOT)
        result = {"status": "passed", "evidence_type": "actual Blender integration",
                  "positive_workspace": good["workspace"], "negative_workspace": bad["workspace"],
                  "negative_blender_exit": 17, "negative_errors": ["coordinates"]}
        write_json(workspace_file(Path(good["workspace"]), "qualification.json"), result)
        print(json.dumps(result, indent=2))
    except (LabError, DoctrineError, KeyError) as exc:
        print(f"INTEGRATION FAILED (not skipped): {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
