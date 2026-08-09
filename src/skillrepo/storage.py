"""Sichere und atomare Dateioperationen."""

from __future__ import annotations

import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Any


def ensure_layout(root: Path) -> None:
    for relative in (
        "skills", "agents", ".system/state", ".system/proposals", ".system/backups",
        ".system/logs", ".system/locks",
    ):
        (root / relative).mkdir(parents=True, exist_ok=True)


def assert_within(path: Path, root: Path) -> Path:
    resolved_root = root.resolve()
    resolved_path = path.resolve()
    if not resolved_path.is_relative_to(resolved_root):
        raise ValueError(f"Pfad liegt außerhalb des erlaubten Bereichs: {path}")
    return resolved_path


def atomic_write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except Exception:
        try:
            Path(temporary).unlink(missing_ok=True)
        except OSError:
            pass
        raise


def atomic_write_text(path: Path, text: str) -> None:
    atomic_write_bytes(path, text.encode("utf-8"))


def atomic_write_json(path: Path, data: Any) -> None:
    atomic_write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def backup_file(path: Path, backup_root: Path, root: Path) -> Path | None:
    if not path.exists():
        return None
    relative = path.resolve().relative_to(root.resolve())
    destination = backup_root / relative
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
    return destination


def restore_backup(backup_root: Path, root: Path) -> None:
    if not backup_root.exists():
        return
    for backup in sorted((p for p in backup_root.rglob("*") if p.is_file())):
        relative = backup.relative_to(backup_root)
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(backup, destination)


def move_within(source: Path, destination: Path, root: Path) -> None:
    assert_within(source, root)
    assert_within(destination.parent, root)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(source), str(destination))
