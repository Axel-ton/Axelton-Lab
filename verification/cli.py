"""Command-line interface for the independent verification engine."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .engine import load_record, verify_record


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify an execution record and its evidence files.")
    parser.add_argument("record", type=Path, help="Path to an execution-record JSON file")
    parser.add_argument("--evidence-root", type=Path, default=Path("."), help="Root directory for relative evidence paths")
    parser.add_argument("--output", type=Path, help="Optional path for the JSON verification report")
    args = parser.parse_args()

    try:
        record = load_record(args.record)
        report = verify_record(record, args.evidence_root)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.exit(1, f"verification error: {exc}\n")

    rendered = json.dumps(report.to_dict(), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report.status == "VERIFIED" else (2 if report.status == "UNVERIFIED" else 3)


if __name__ == "__main__":
    raise SystemExit(main())
