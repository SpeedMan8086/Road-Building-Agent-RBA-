"""ENG-002 lab CLI for engineers only; never registered with rba.tools."""

import argparse
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab.contracts import LabError
from lab.runner import run_lab
from rba.doctrine import DoctrineError, load_doctrine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", required=True, type=Path)
    parser.add_argument("--output-parent", type=Path, default=Path(tempfile.gettempdir()))
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--negative-test", action="store_true", help="Fixed 0.01 m vertex corruption; expect exit 1")
    args = parser.parse_args()
    try:
        load_doctrine(ROOT)
        report = run_lab(args.blender, args.output_parent, timeout=args.timeout,
                         case="coordinate_shift" if args.negative_test else "nominal")
    except (LabError, DoctrineError) as exc:
        print(f"LAB FAILED: {exc}", file=sys.stderr)
        return 1
    print(f"LAB PASSED: {report['workspace']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
