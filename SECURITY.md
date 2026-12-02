# Security

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting for this repository. Do not include credentials or private repository content in a public issue.

## Design properties

- The scanner uses only the Python standard library and makes no network requests.
- Repository files are treated as data and are never imported or executed.
- Git is called with a fixed argument list and no shell.
- Only tracked text files under allow-listed suffixes are read.
- Path traversal, absolute paths, symlinks, hardlinks, excluded directories, oversized files, and invalid UTF-8 are skipped.
- Reports are bounded to 200 findings and 5,000 scanned files.
- Classification reasons are derived from a fixed vocabulary. Raw comment text and owner identities are never included.
- The GitHub workflow has read-only contents permission and pinned Action commits.
- Pull request runs do not execute repository tests or install repository code.
- No secrets or third-party services are required.

## Residual risks

No software is guaranteed vulnerability-free. GitHub-hosted runner availability and vulnerabilities in pinned upstream Actions remain external risks. Pull request content is untrusted and should never be granted additional workflow permissions.
