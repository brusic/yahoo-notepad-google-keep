# Yahoo Notepad to Google Keep

Imports the plaintext notes in `Notepad/Unfiled/` inside a Yahoo export archive
into Google Keep. Imported notes use the title `yahoo-<source filename>`, are
labeled `yahoo`, and are skipped on later runs when that title already exists.

## Commands

Install the project dependencies:

```sh
uv sync
```

Run all tests:

```sh
uv run pytest
```

Run one test:

```sh
uv run pytest tests/test_importer.py::test_import_notes_creates_missing_label_and_labels_new_notes
```

Run the importer with the archive in this directory:

```sh
uv run yahoo-keep-import
```

Provide a different archive path as the positional argument:

```sh
uv run yahoo-keep-import /path/to/yahoo.zip
```

Preview the titles that would be imported without prompting for credentials or
accessing Google Keep:

```sh
uv run yahoo-keep-import --dry-run
uv run yahoo-keep-import --dry-run /path/to/yahoo.zip
```

The command prompts for the Google account email and master token. The token
prompt is hidden and credentials are not written to disk.
