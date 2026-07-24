"""Command-line entry point for the Yahoo Notepad importer."""

from __future__ import annotations

import argparse
from getpass import getpass
from pathlib import Path
from typing import Sequence

from yahoo_keep_importer.importer import ImportResult, import_notes, read_yahoo_notes


class GKeepClient:
    """Adapter from gkeepapi's camel-case API to the import workflow."""

    def __init__(self, keep: object) -> None:
        self._keep = keep

    @classmethod
    def authenticate(cls, email: str, master_token: str) -> GKeepClient:
        import gkeepapi

        keep = gkeepapi.Keep()
        keep.authenticate(email, master_token)
        return cls(keep)

    def find_label(self, name: str) -> object | None:
        return self._keep.findLabel(name)

    def create_label(self, name: str) -> object:
        return self._keep.createLabel(name)

    def existing_titles(self) -> set[str]:
        return {note.title for note in self._keep.all()}

    def create_note(self, title: str, text: str) -> object:
        return self._keep.createNote(title, text)

    def add_label(self, note: object, label: object) -> None:
        note.labels.add(label)

    def sync(self) -> None:
        self._keep.sync()


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Import Yahoo Notepad entries from a ZIP archive into Google Keep."
    )
    parser.add_argument(
        "archive",
        type=Path,
        nargs="?",
        default=Path("yahoo.zip"),
        help="Yahoo export archive (default: yahoo.zip)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print titles from the archive without accessing Google Keep",
    )
    return parser.parse_args(argv)


def run_import(archive_path: Path, email: str, master_token: str) -> ImportResult:
    client = GKeepClient.authenticate(email, master_token)
    return import_notes(client, read_yahoo_notes(archive_path))


def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    notes = read_yahoo_notes(args.archive)
    if args.dry_run:
        for note in notes:
            print(note.title)
        return

    email = input("Google Keep email: ").strip()
    master_token = getpass("Google master token: ")
    client = GKeepClient.authenticate(email, master_token)
    result = import_notes(client, notes)
    print(f"Imported {result.created} note(s); skipped {result.skipped} existing note(s).")


if __name__ == "__main__":
    main()
