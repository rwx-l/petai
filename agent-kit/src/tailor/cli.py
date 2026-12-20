"""Inspect project gaps, archived records and historical bookmarks."""

import argparse
import json
import sqlite3
import subprocess
import sys
from datetime import date
from pathlib import Path

from tailor import ReviewError, automatic, bookmarks, gaps, hosts, index, memory, metrics, traces
from tailor.project import project_root
from tailor.review import SOURCES, file_records, obj, prepare
lazy from tailor import collector


def add_review_arguments(parser: argparse.ArgumentParser, target_help: str) -> None:
    parser.add_argument("source", choices=SOURCES)
    add_target(parser, target_help)


def add_target(parser: argparse.ArgumentParser, target_help: str) -> None:
    parser.add_argument("target", help=target_help)
    parser.add_argument("--start", type=int, default=1, help="First evidence record (1-based).")
    parser.add_argument("--end", type=int, help="Last evidence record, inclusive.")
    parser.add_argument("--skill", help="Include this project's current skill as a candidate.")


def manage_gaps(db: sqlite3.Connection, project: str, args: argparse.Namespace) -> None:
    if args.id is None:
        for item in gaps.inventory(db, project, args.status):
            print(json.dumps(item))
    else:
        identifier = args.id
        if args.resolve:
            gaps.resolve(db, project, identifier, args.resolve, args.reason)
        elif args.merge_into:
            gaps.merge(db, project, identifier, args.merge_into, args.reason)
        elif args.split:
            identifier = gaps.split(db, project, identifier, args.split, args.evidence, args.reason)
        print(json.dumps(gaps.detail(db, project, identifier)))


def local(args: argparse.Namespace) -> None:
    project = str(project_root())
    with bookmarks.storage() as db:
        match args.source:
            case "traces":
                rows = traces.read(db, args.trace, args.limit)
                print(traces.otlp(rows) if args.otlp else json.dumps(rows))
            case "metrics":
                points = metrics.read(db, args.day)
                if args.otlp:
                    print(metrics.otlp(points))
                else:
                    print(json.dumps([point.summary() for point in points]))
            case "gaps":
                manage_gaps(db, project, args)
            case "index":
                if args.rebuild and not args.apply:
                    print(json.dumps({"rebuild": project, "apply": False}))
                    return
                print(json.dumps(index.build(db, project, rebuild=args.rebuild)))
            case "recall":
                print(
                    json.dumps(
                        memory.recall(
                            db,
                            project,
                            args.query,
                            args.mode,
                            args.limit,
                            args.since,
                            args.until,
                            args.event,
                            distinct_chats=args.distinct_chats,
                        )
                    )
                )
            case "evidence":
                print(json.dumps(memory.evidence(db, project, args.chat, args.end)))
            case "discover":
                print(
                    json.dumps(
                        {
                            "notice": "Shared terms are leads. Check the evidence for each occurrence.",
                            "leads": memory.discover(db, project, args.limit),
                        }
                    )
                )


def positive(value: str) -> int:
    if int(value) < 1:
        message = "Use a positive number."
        raise argparse.ArgumentTypeError(message)
    return int(value)


def index_commands(commands: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    build = commands.add_parser("index", help="Finish local indexing for the current project.")
    build.add_argument(
        "--rebuild", action="store_true", help="Preview rebuilding from the archive."
    )
    build.add_argument("--apply", action="store_true", help="Apply the rebuild.")
    recall = commands.add_parser("recall", help="Find earlier project evidence with context.")
    recall.add_argument("query")
    recall.add_argument(
        "--mode", choices=("hybrid", "exact", "semantic", "lexical"), default="hybrid"
    )
    recall.add_argument("--since", type=memory.date, help="UTC date YYYY-MM-DD inclusive.")
    recall.add_argument("--until", type=memory.date, help="UTC date YYYY-MM-DD exclusive.")
    recall.add_argument("--event", choices=("user", "assistant", "edit", "question"))
    recall.add_argument("--limit", type=positive, default=10)
    recall.add_argument(
        "--distinct-chats", action="store_true", help="Keep the first ranked match per chat."
    )
    evidence = commands.add_parser("evidence", help="Verify and read a project conversation.")
    evidence.add_argument("chat")
    evidence.add_argument("--end", type=positive, help="Last record, inclusive.")
    discover = commands.add_parser(
        "discover", help="Find recurring gaps and questions across chats."
    )
    discover.add_argument("--limit", type=positive, default=10)
    preflight = commands.add_parser("preflight", help="Read a host prompt event on stdin.")
    preflight.add_argument("host", choices=("codex", "claude", "opencode"))


def manage(args: argparse.Namespace) -> None:
    match args.source:
        case "feedback":
            bookmarks.feedback(args.id, args.rating)
        case "auto":
            if args.action != "status":
                automatic.configure(args.action == "enable")
            print(automatic.status())
        case "retry":
            print(automatic.retry(apply=args.apply))
        case "import-history":
            print(hosts.import_history())
        case "chats":
            if args.project:
                with bookmarks.storage() as db:
                    for row in memory.inventory(db, str(project_root())):
                        print(json.dumps(dict(row)))
            else:
                sys.stdout.write(automatic.chats())
        case "forget":
            print(automatic.forget(args.id, apply=args.apply))


def background(args: argparse.Namespace) -> int:
    try:
        if args.source == "preflight":
            print(memory.hook(args.host, obj(json.load(sys.stdin))))
        elif args.source == "process":
            automatic.work(args.id)
        else:
            hosts.completed(args.host, obj(json.load(sys.stdin)))
            if args.host == "codex":
                print("{}")
    except automatic.FAILURES:
        # A host must never ask for permission or retry because capture failed.
        return 0
    return 0


def dispatch(args: argparse.Namespace) -> None:
    match args.source:
        case "feedback" | "auto" | "retry" | "import-history" | "chats" | "forget":
            manage(args)
        case "index" | "recall" | "discover" | "evidence" | "gaps" | "metrics" | "traces":
            local(args)
        case "export":
            print(json.dumps(collector.export(args.endpoint, apply=args.apply)))
        case "pending" | "dismissed":
            sys.stdout.write(bookmarks.pending(dismissed=args.source == "dismissed"))
        case "open":
            sys.stdout.writelines(bookmarks.open_bookmark(args.id, args.skill))
        case "resolve":
            bookmarks.resolve(args.id, args.finding, args.reason)
        case _:
            records = file_records(args.source, Path(args.target))
            sys.stdout.write(prepare(args.source, records, args.start, args.end, args.skill))


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect project gaps and preview local evidence.")
    commands = parser.add_subparsers(dest="source", required=True)
    index_commands(commands)
    export = commands.add_parser(
        "export", help="Preview sending metrics and unsent spans to an OTLP/HTTP collector."
    )
    export.add_argument("--endpoint", required=True, help="Collector base URL without credentials.")
    export.add_argument("--apply", action="store_true", help="Send the previewed data.")
    trace_cmd = commands.add_parser(
        "traces", help="Inspect recent local spans without conversation content."
    )
    trace_cmd.add_argument("--trace", help="Filter by the random trace ID.")
    trace_cmd.add_argument("--limit", type=positive, default=100)
    trace_cmd.add_argument("--otlp", action="store_true")
    report = commands.add_parser("metrics", help="Read local Tailor metrics across projects.")
    view = report.add_mutually_exclusive_group()
    view.add_argument("--day", type=date.fromisoformat, help="Show one UTC day (YYYY-MM-DD).")
    view.add_argument(
        "--otlp", action="store_true", help="Print cumulative OTLP/JSON for a metrics receiver."
    )
    gap = commands.add_parser("gaps", help="List or inspect this project's gaps.")
    gap.add_argument("id", nargs="?", help="Show evidence and assessment history.")
    action = gap.add_mutually_exclusive_group()
    action.add_argument("--status", choices=gaps.STATES)
    action.add_argument("--resolve", choices=gaps.OUTCOMES, help="Record a skill recommendation.")
    action.add_argument("--merge-into", metavar="ID")
    action.add_argument("--split", metavar="SUBJECT", help="Move selected evidence to a new gap.")
    gap.add_argument("--evidence", nargs="+", metavar="ID")
    gap.add_argument(
        "--reason", help="Required for changes. Future reviews can receive this reason."
    )
    for source in SOURCES:
        add_target(
            commands.add_parser(source, help=f"Preview {source} evidence."),
            "Transcript file or OpenCode JSON export.",
        )
    commands.add_parser("pending", help="List historical bookmarks awaiting review.")
    commands.add_parser("dismissed", help="List dismissed bookmarks for recovery.")
    rate = commands.add_parser("feedback", help="Rank similar bookmarks across projects locally.")
    rate.add_argument("id")
    rate.add_argument("rating", choices=("useful", "dismiss", "clear"))
    settings = commands.add_parser("auto", help="Manage automatic ChatGPT reviews on this machine.")
    settings.add_argument("action", choices=("status", "enable", "disable"))
    retry = commands.add_parser(
        "retry", help="Preview failed or stalled reviews before resubmitting."
    )
    retry.add_argument("--apply", action="store_true", help="Retry using ChatGPT account usage.")
    commands.add_parser("import-history", help="Import this project's saved chats locally.")
    chats = commands.add_parser("chats", help="List archived conversation IDs.")
    chats.add_argument(
        "--project",
        action="store_true",
        help="List chats with gap and historical bookmark counts.",
    )
    forget = commands.add_parser("forget", help="Preview removal of a chat and its evidence links.")
    forget.add_argument("id")
    forget.add_argument("--apply", action="store_true")
    hook = commands.add_parser("hook", help="Receive a completed host turn on stdin.")
    hook.add_argument("host", choices=("codex", "claude", "opencode"))
    worker = commands.add_parser("process", help="Process one queued review.")
    worker.add_argument("id")
    show = commands.add_parser("open", help="Show a bookmark and its original evidence.")
    show.add_argument("id")
    show.add_argument("--skill", help="Include a current project skill.")
    resolve = commands.add_parser("resolve", help="Record an inspection of a historical bookmark.")
    resolve.add_argument("id")
    resolve.add_argument("--finding", required=True)
    resolve.add_argument("--reason", required=True)
    args = parser.parse_args()
    if args.source == "gaps":
        change = args.resolve or args.merge_into or args.split
        if change and not (args.id and args.reason and args.reason.strip()):
            gap.error("A change requires a gap ID and --reason.")
        if bool(args.split) != bool(args.evidence):
            gap.error("Use --split and --evidence together.")
        if (args.id and args.status) or (args.reason and not change):
            gap.error("Use --status for lists and --reason for changes.")

    if args.source in ("process", "hook", "preflight"):
        return background(args)
    try:
        dispatch(args)
    except ReviewError as exc:
        print(f"{parser.prog}: {exc}", file=sys.stderr)
        return 1
    except subprocess.SubprocessError, ValueError:
        print(f"{parser.prog}: Local indexing failed. Retry to resume.", file=sys.stderr)
        return 1
    except OSError, sqlite3.Error:
        print(f"{parser.prog}: Cannot access local bookmarks.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
