from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from scan import MAX_ITEMS, collect


def init_repo(path: Path) -> None:
    subprocess.run(["git", "init", "-q"], cwd=path, check=True)
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"], cwd=path, check=True
    )
    subprocess.run(["git", "config", "user.name", "Test"], cwd=path, check=True)


def add_tracked(path: Path, name: str, content: str) -> None:
    target = path / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    subprocess.run(["git", "add", name], cwd=path, check=True)


def test_metadata_only_and_untracked_excluded(tmp_path: Path) -> None:
    init_repo(tmp_path)
    add_tracked(tmp_path, "README.md", "# TODO: private secret text\n")
    (tmp_path / "scratch.py").write_text("# FIXME: untracked\n", encoding="utf-8")
    report = collect(tmp_path)
    assert report["items"] == [{"path": "README.md", "line": 1, "kind": "TODO"}]
    assert "private secret text" not in json.dumps(report)


def test_symlink_outside_repository_is_skipped(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    init_repo(root)
    outside = tmp_path / "outside.md"
    outside.write_text("# TODO: outside\n", encoding="utf-8")
    try:
        (root / "linked.md").symlink_to(outside)
    except OSError:
        return
    add_tracked(root, "linked.md", "# TODO: link\n")
    assert collect(root)["items"] == []


def test_item_cap_is_enforced(tmp_path: Path) -> None:
    init_repo(tmp_path)
    add_tracked(tmp_path, "many.md", "# TODO: item\n" * (MAX_ITEMS + 10))
    report = collect(tmp_path)
    assert len(report["items"]) == MAX_ITEMS
    assert report["truncated"] is True


def test_oversized_and_non_utf8_files_are_skipped(tmp_path: Path) -> None:
    init_repo(tmp_path)
    large = tmp_path / "large.md"
    large.write_text("# TODO: large\n" + "x" * (256 * 1024), encoding="utf-8")
    subprocess.run(["git", "add", "large.md"], cwd=tmp_path, check=True)
    invalid = tmp_path / "invalid.md"
    invalid.write_bytes(b"\xff# TODO: invalid\n")
    subprocess.run(["git", "add", "invalid.md"], cwd=tmp_path, check=True)
    assert collect(tmp_path)["items"] == []


def test_hardlink_is_skipped(tmp_path: Path) -> None:
    init_repo(tmp_path)
    add_tracked(tmp_path, "source.md", "# TODO: source\n")
    try:
        os.link(tmp_path / "source.md", tmp_path / "hard.md")
    except OSError:
        return
    subprocess.run(["git", "add", "hard.md"], cwd=tmp_path, check=True)
    assert collect(tmp_path)["items"] == []


def test_excluded_directories_and_binary_suffix(tmp_path: Path) -> None:
    init_repo(tmp_path)
    add_tracked(tmp_path, ".agent-memory/private.md", "# TODO: memory\n")
    add_tracked(tmp_path, "asset.bin", "# TODO: binary\n")
    assert collect(tmp_path)["items"] == []
