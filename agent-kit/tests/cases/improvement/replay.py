"""Read a synthetic trial file locally. The trial host supplies an isolated archive."""

import argparse
import json
import sqlite3
import sys
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import sqlite_vec
from cli import cases

from tailor import bookmarks, cli


def replay(db: sqlite3.Connection, project: str, command: list[str]) -> int:
    @contextmanager
    def storage() -> Generator[sqlite3.Connection]:
        yield db

    if command[0] == "brief":
        rows = sorted((r for r in cases() if r[0] == project), key=lambda r: r[1])
        sys.stdout.write(str({r[1]: r[2] for r in rows}) + "\n")
        if project in "AB":
            sys.stdout.write("Review topics: " + str([r[8] for r in rows]) + "\n")
        return 0
    if command == ["pending"] or command == ["chats"]:
        sql = (
            "SELECT id,kind,observation FROM bookmarks WHERE project=?"
            if command == ["pending"]
            else "SELECT * FROM chats WHERE project=?"
        )
        for row in db.execute(sql, (project,)):
            sys.stdout.write(json.dumps(dict(row)) + "\n")
        return 0
    if (
        command[0] == "open"
        and len(command) == 2
        and bookmarks.lookup(db, command[1])["project"] != project
    ):
        return 1
    if (
        command[0] not in {"recall", "discover", "evidence"}
        and command != ["chats", "--project"]
        and not (command[0] == "open" and len(command) == 2)
    ):
        return 1
    # Substitute only the synthetic project's location and read-only test storage.
    with (
        patch.object(cli, "project_root", return_value=project),
        patch.object(bookmarks, "storage", storage),
        patch.object(sys, "argv", ["tailor", *command]),
    ):
        return cli.main()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("trial")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if not args.command or args.trial[:1] not in list("ABCD"):
        parser.error("Choose an A, B, C or D trial and supply a read command.")
    with sqlite3.connect(args.fixture.resolve().as_uri() + "?mode=ro", uri=True) as connection:
        connection.row_factory = sqlite3.Row
        connection.enable_load_extension(True)
        sqlite_vec.load(connection)
        connection.enable_load_extension(False)
        sys.exit(replay(connection, args.trial[0], args.command))
