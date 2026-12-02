# Security properties

- Standard-library-only scanner; no third-party dependencies.
- Fixed Git argument list, no shell execution, no network access.
- Only tracked files with allow-listed text suffixes are read.
- Absolute paths, parent traversal, symlinks, hardlinks, excluded directories, files over 256 KiB, and invalid UTF-8 are skipped.
- Scanning stops at 1,000 files or 100 findings.
- Reports contain only path, line number, and marker type. Source excerpts and author information are never emitted.
- Workflow has `contents: read` only and cannot push, comment, or modify repository contents.
- Actions are pinned to immutable commit hashes.
- Checkout does not persist credentials.
- No secrets, publisher workflow, HTML generation, external services, or debug artifact uploads.

## Residual risk

No system is guaranteed free of vulnerabilities. The main residual risks are GitHub-hosted runner availability and vulnerabilities in the pinned upstream Actions. The scanner itself has no execution sink for repository content and emits only bounded metadata.
