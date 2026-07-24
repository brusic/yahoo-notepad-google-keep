from __future__ import annotations

import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from yahoo_keep_importer.importer import (
    YAHOO_LABEL,
    import_notes,
    read_yahoo_notes,
)


@dataclass(frozen=True)
class FakeLabel:
    name: str


@dataclass
class FakeNote:
    title: str
    text: str
    labels: set[FakeLabel] = field(default_factory=set)


class FakeKeepClient:
    def __init__(self, existing_titles: set[str] | None = None) -> None:
        self.labels: dict[str, FakeLabel] = {}
        self.notes = [
            FakeNote(title=title, text="existing")
            for title in existing_titles or set()
        ]
        self.synced = False

    def find_label(self, name: str) -> FakeLabel | None:
        return self.labels.get(name)

    def create_label(self, name: str) -> FakeLabel:
        label = FakeLabel(name)
        self.labels[name] = label
        return label

    def existing_titles(self) -> set[str]:
        return {note.title for note in self.notes}

    def create_note(self, title: str, text: str) -> FakeNote:
        note = FakeNote(title=title, text=text)
        self.notes.append(note)
        return note

    def add_label(self, note: FakeNote, label: FakeLabel) -> None:
        note.labels.add(label)

    def sync(self) -> None:
        self.synced = True


def write_archive(path: Path, entries: dict[str, str]) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        for name, body in entries.items():
            archive.writestr(name, body)


def test_read_yahoo_notes_uses_unfiled_text_files_and_filename_stems(
    tmp_path: Path,
) -> None:
    archive = tmp_path / "yahoo.zip"
    write_archive(
        archive,
        {
            "Notepad/Unfiled/First Note.txt": "first body",
            "Notepad/Unfiled/second.txt": "",
            "Notepad/Other/ignored.txt": "ignored",
            "calendar_settings.json": "{}",
        },
    )

    notes = read_yahoo_notes(archive)

    assert [(note.title, note.body) for note in notes] == [
        ("yahoo-First Note", "first body"),
        ("yahoo-second", ""),
    ]


def test_import_notes_creates_missing_label_and_labels_new_notes(tmp_path: Path) -> None:
    archive = tmp_path / "yahoo.zip"
    write_archive(archive, {"Notepad/Unfiled/Ideas.txt": "A thought"})
    client = FakeKeepClient()

    result = import_notes(client, read_yahoo_notes(archive))

    assert result.created == 1
    assert result.skipped == 0
    assert client.labels[YAHOO_LABEL].name == YAHOO_LABEL
    assert [(note.title, note.text) for note in client.notes] == [
        ("yahoo-Ideas", "A thought")
    ]
    assert client.notes[0].labels == {client.labels[YAHOO_LABEL]}
    assert client.synced is True


def test_import_notes_skips_existing_titles_and_does_not_sync_when_unchanged(
    tmp_path: Path,
) -> None:
    archive = tmp_path / "yahoo.zip"
    write_archive(archive, {"Notepad/Unfiled/Ideas.txt": "A thought"})
    client = FakeKeepClient(existing_titles={"yahoo-Ideas"})

    result = import_notes(client, read_yahoo_notes(archive))

    assert result.created == 0
    assert result.skipped == 1
    assert client.synced is False


def test_read_yahoo_notes_requires_notepad_entries(tmp_path: Path) -> None:
    archive = tmp_path / "yahoo.zip"
    write_archive(archive, {"calendar_settings.json": "{}"})

    with pytest.raises(ValueError, match="No Yahoo Notepad text files"):
        read_yahoo_notes(archive)
