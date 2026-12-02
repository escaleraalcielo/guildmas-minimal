# Guildmas minimal

A read-only Factory Automation that turns pull requests into a metadata-only TODO digest.

## Behavior

- Triggers on non-draft pull requests and manual dispatch.
- Runs every Monday at 12:00 UTC.
- Scans tracked UTF-8 text files up to 256 KiB.
- Reports at most 100 TODO/FIXME/HACK/XXX locations.
- Publishes a JSON artifact and GitHub Actions job summary.
- Includes no source excerpts, author data, secrets, or local memory.
- Uses `contents: read` only, pinned Actions, no third-party dependencies, no network calls in the scanner, and no write-back workflow.

## Local use

```bash
python scan.py
```

## Guildmas submission

On every non-draft pull request, this automation publishes a bounded, privacy-safe holiday inventory of repository TODO markers.

- Repository: https://github.com/escaleraalcielo/guildmas-minimal
- Runs: https://github.com/escaleraalcielo/guildmas-minimal/actions
