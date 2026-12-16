"""Offline transcript preview for Skills Tailor."""

import argparse
import sys
from pathlib import Path

from skills_tailor import ReviewError
from skills_tailor.review import SOURCES, file_records, prepare


def add_review_arguments(parser: argparse.ArgumentParser, target_help: str) -> None:
    parser.add_argument("source", choices=SOURCES)
    parser.add_argument("target", help=target_help)
    parser.add_argument("--start", type=int, default=1, help="First evidence record (1-based).")
    parser.add_argument("--end", type=int, help="Last evidence record, inclusive.")
    parser.add_argument("--skill", help="Include this project's current skill as a candidate.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Print a local JSONL preview for a skill review.")
    add_review_arguments(parser, "Transcript file or OpenCode JSON export.")
    args = parser.parse_args()
    records = file_records(args.source, Path(args.target))
    try:
        packet = prepare(args.source, records, args.start, args.end, args.skill)
    except ReviewError as exc:
        print(f"{parser.prog}: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(packet)
    return 0


if __name__ == "__main__":
    sys.exit(main())
