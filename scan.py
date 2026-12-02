"""Print a bounded, privacy-safe Guildmas TODO inventory as JSON.

Only tracked, UTF-8 text files under 256 KiB are read. The report contains
paths, line numbers, and marker types, never source excerpts or author data.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

MAX_FILES = 1_000
MAX_ITEMS = 100
MAX_FILE_BYTES = 256 * 1024
SUFFIXES = frozenset(
    {
        ".md",
        ".py",
        ".js",
        ".ts",
        ".tsx",
        ".jsx",
        ".go",
        ".rs",
        ".java",
        ".kt",
        ".rb",
        ".php",
        ".cs",
        ".c",
        ".h",
        ".cpp",
        ".hpp",
        ".swift",
        ".sh",
        ".ps1",
        ".sql",
        ".yaml",
        ".yml",
        ".toml",
        ".json",
    }
)
SKIP_DIRS = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "node_modules",
        "dist",
        "build",
        "target",
        "__pycache__",
        ".agent-memory",
        ".factory",
        "vendor",
    }
)
MARKER = re.compile(r"\b(?:TODO|FIXME|HACK|XXX)\b")


def git(root: Path, *args: str) -> str:
    """Run a fixed Git query without a shell or caller-supplied revision."""
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="strict",
        timeout=30,
    ).stdout


def collect(root: Path) -> dict[str, object]:
    """Collect at most MAX_ITEMS metadata-only findings."""
    root = root.resolve()
    items: list[dict[str, object]] = []
    truncated = False
    files = git(root, "ls-files", "-z").split("\0")
    scanned = 0
    for relative in files:
        if not relative or len(items) >= MAX_ITEMS or scanned >= MAX_FILES:
            truncated = len(items) >= MAX_ITEMS or scanned >= MAX_FILES
            break
        rel = Path(relative)
        if rel.is_absolute() or ".." in rel.parts or rel.suffix.lower() not in SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        path = root / rel
        try:
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                continue
            stat = path.stat()
            if stat.st_size > MAX_FILE_BYTES or stat.st_nlink > 1:
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        scanned += 1
        for number, line in enumerate(text.splitlines(), 1):
            match = MARKER.search(line)
            if match:
                items.append(
                    {
                        "path": rel.as_posix(),
                        "line": number,
                        "kind": match.group().upper(),
                    }
                )
                if len(items) >= MAX_ITEMS:
                    truncated = True
                    break
        if truncated:
            break
    return {"schema": 1, "items": items, "truncated": truncated}


def main() -> None:
    report = collect(Path.cwd())
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
