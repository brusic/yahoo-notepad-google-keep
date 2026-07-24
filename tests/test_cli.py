from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from yahoo_keep_importer import cli
from yahoo_keep_importer.importer import SourceNote


def test_parse_args_uses_yahoo_zip_by_default() -> None:
    args = cli.parse_args([])

    assert args.archive == Path("yahoo.zip")
    assert args.dry_run is False


def test_parse_args_accepts_archive_path_and_dry_run() -> None:
    args = cli.parse_args(["--dry-run", "export.zip"])

    assert args.archive == Path("export.zip")
    assert args.dry_run is True


def test_dry_run_prints_titles_without_authenticating(
    monkeypatch, capsys
) -> None:
    monkeypatch.setattr(
        cli,
        "read_yahoo_notes",
        lambda _: [
            SourceNote(title="yahoo-First", body="one"),
            SourceNote(title="yahoo-Second", body="two"),
        ],
    )

    def fail_authentication(*_args: object) -> None:
        raise AssertionError("dry run must not authenticate")

    monkeypatch.setattr(cli.GKeepClient, "authenticate", fail_authentication)

    cli.main(["--dry-run", "export.zip"])

    assert capsys.readouterr().out == "yahoo-First\nyahoo-Second\n"


def test_gkeep_client_authenticates_with_master_token(monkeypatch) -> None:
    class FakeKeep:
        def __init__(self) -> None:
            self.authenticate_args: tuple[str, str] | None = None

        def authenticate(self, email: str, master_token: str) -> None:
            self.authenticate_args = (email, master_token)

    keep = FakeKeep()
    monkeypatch.setitem(
        __import__("sys").modules,
        "gkeepapi",
        SimpleNamespace(Keep=lambda: keep),
    )

    client = cli.GKeepClient.authenticate("person@example.com", "test-master-token")

    assert client._keep is keep
    assert keep.authenticate_args == ("person@example.com", "test-master-token")
