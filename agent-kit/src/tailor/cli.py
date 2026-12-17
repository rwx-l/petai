"""Offline transcript preview and local bookmarks for Tailor."""

import argparse
import sqlite3
import sys
from pathlib import Path

from tailor import ReviewError, bookmarks
from tailor.review import SOURCES, file_records, prepare


def add_review_arguments(parser: argparse.ArgumentParser, target_help: str) -> None:
    parser.add_argument("source", choices=SOURCES)
    add_target(parser, target_help)


def add_target(parser: argparse.ArgumentParser, target_help: str) -> None:
    parser.add_argument("target", help=target_help)
    parser.add_argument("--start", type=int, default=1, help="First evidence record (1-based).")
    parser.add_argument("--end", type=int, help="Last evidence record, inclusive.")
    parser.add_argument("--skill", help="Include this project's current skill as a candidate.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bookmark conversations and preview local evidence."
    )
    commands = parser.add_subparsers(dest="source", required=True)
    for source in SOURCES:
        add_target(
            commands.add_parser(source, help=f"Preview {source} evidence."),
            "Transcript file or OpenCode JSON export.",
        )
    capture = commands.add_parser("bookmark", help="Mark the active Codex conversation so far.")
    capture.add_argument("kind", choices=bookmarks.KINDS, help="Why revisit this conversation?")
    capture.add_argument("observation", help="One non-sensitive fact, up to 160 characters.")
    commands.add_parser("pending", help="List pending bookmarks without reading transcripts.")
    show = commands.add_parser("open", help="Show a bookmark and its original evidence.")
    show.add_argument("id")
    show.add_argument("--skill", help="Include a current project skill.")
    resolve = commands.add_parser("resolve", help="Record an inspection and finish a review.")
    resolve.add_argument("id")
    resolve.add_argument("--finding", required=True)
    resolve.add_argument("--reason", required=True)
    args = parser.parse_args()

    try:
        match args.source:
            case "bookmark":
                bookmarks.bookmark(args.kind, args.observation)
            case "pending":
                sys.stdout.write(bookmarks.pending())
            case "open":
                sys.stdout.writelines(bookmarks.open_bookmark(args.id, args.skill))
            case "resolve":
                bookmarks.resolve(args.id, args.finding, args.reason)
            case _:
                records = file_records(args.source, Path(args.target))
                sys.stdout.write(prepare(args.source, records, args.start, args.end, args.skill))
    except ReviewError as exc:
        print(f"{parser.prog}: {exc}", file=sys.stderr)
        return 1
    except OSError, sqlite3.Error:
        print(f"{parser.prog}: Cannot access local bookmarks.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
