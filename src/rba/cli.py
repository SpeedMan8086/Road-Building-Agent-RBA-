"""Human-mediated read-only CLI. No model adapter or production actions."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from rba.doctrine import DoctrineError
from rba.tools import ToolDenied, ToolName, ToolRequest, dispatch


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--tool", default=ToolName.DOCTRINE_SUMMARY.value)
    args = parser.parse_args(argv)
    try:
        try:
            name = ToolName(args.tool)
        except ValueError:
            raise ToolDenied("Tool is not allowlisted; mutations are disabled") from None
        result = dispatch(ToolRequest(name), repository=args.repository)
    except (DoctrineError, ToolDenied) as exc:
        print(f"RBA denied: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(asdict(result), sort_keys=True))
    return 0
