# Repository Instructions

## Architecture

This workspace currently contains a single export archive, `yahoo.zip`, rather
than an executable application. Its payload combines:

- iCalendar (`.ics`) exports for Yahoo Mail events, Planner tasks, and a
  personal calendar.
- Plaintext notes under `Notepad/Unfiled/`.
- `calendar_settings.json` for calendar configuration.

Keep the archive's internal paths and file formats intact when transforming or
repackaging the export. Treat `.ics` files as iCalendar data and note files as
independent UTF-8 plaintext documents; do not merge, rename, or normalize
entries unless the requested migration explicitly requires it.

## Data Handling Conventions

- Preserve calendar event/task fields and timestamps verbatim unless a
  requested conversion calls for a documented mapping.
- Preserve note filenames and the `Notepad/Unfiled/` hierarchy so imports can
  retain their existing organization.
- Make transformations reproducible: use scripts or documented commands that
  operate on the archive contents rather than manually editing individual
  exported records.
