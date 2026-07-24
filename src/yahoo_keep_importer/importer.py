"""Core archive-to-Google Keep import workflow."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Protocol
from zipfile import ZipFile

YAHOO_LABEL = "yahoo"
NOTEPAD_PREFIX = "Notepad/Unfiled/"


@dataclass(frozen=True)
class SourceNote:
    """A single Yahoo Notepad text export."""

    title: str
    body: str


@dataclass(frozen=True)
class ImportResult:
    """Counts produced by an import attempt."""

    created: int
    skipped: int


class KeepClient(Protocol):
    """The Google Keep operations required by the importer."""

    def find_label(self, name: str) -> object | None: ...

    def create_label(self, name: str) -> object: ...

    def existing_titles(self) -> set[str]: ...

    def create_note(self, title: str, text: str) -> object: ...

    def add_label(self, note: object, label: object) -> None: ...

    def sync(self) -> None: ...


def read_yahoo_notes(archive_path: Path) -> list[SourceNote]:
    """Read the Yahoo Notepad text entries from an export archive."""
    with ZipFile(archive_path) as archive:
        names = sorted(
            name
            for name in archive.namelist()
            if name.startswith(NOTEPAD_PREFIX) and name.endswith(".txt")
        )
        notes = [
            SourceNote(
                title=f"yahoo-{PurePosixPath(name).stem}",
                body=archive.read(name).decode("utf-8"),
            )
            for name in names
        ]

    if not notes:
        raise ValueError(f"No Yahoo Notepad text files found in {archive_path}")

    return notes


def import_notes(client: KeepClient, notes: list[SourceNote]) -> ImportResult:
    """Create missing Keep notes, applying the shared Yahoo label."""
    existing_titles = client.existing_titles()
    missing_notes = [note for note in notes if note.title not in existing_titles]
    skipped = len(notes) - len(missing_notes)

    if not missing_notes:
        return ImportResult(created=0, skipped=skipped)

    label = client.find_label(YAHOO_LABEL) or client.create_label(YAHOO_LABEL)
    for source_note in missing_notes:
        note = client.create_note(source_note.title, source_note.body)
        client.add_label(note, label)

    client.sync()
    return ImportResult(created=len(missing_notes), skipped=skipped)
