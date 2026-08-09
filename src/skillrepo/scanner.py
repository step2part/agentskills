"""Erkennung und Sicherheitsprüfung neuer Inbox-Dateien."""

from __future__ import annotations

import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from .config import Repository
from .hashing import sha256_file
from .models import EntityType, PromptRecord, ScanIssue, ScanReport

SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?im)^\s*(?:password|passwd|token|api[_-]?key|secret)\s*[:=]\s*[^\s]+"),
)


class HashStore:
    def __init__(self, path: Path):
        self.path = path
        self.values: set[str] = set()
        if path.exists():
            try:
                import json

                data = json.loads(path.read_text(encoding="utf-8"))
                self.values = set(data.get("hashes", []))
            except (OSError, ValueError):
                self.values = set()

    def contains(self, value: str) -> bool:
        return value in self.values

    def add(self, value: str) -> None:
        self.values.add(value)

    def save(self) -> None:
        from .storage import atomic_write_json

        atomic_write_json(self.path, {"hashes": sorted(self.values)})


def parse_prompt_frontmatter(content: str) -> tuple[dict[str, Any], str]:
    if not content.startswith("---"):
        return {}, content
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, content
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        return {}, content
    raw = yaml.safe_load("\n".join(lines[1:end])) or {}
    if not isinstance(raw, dict):
        raise ValueError("Prompt-Frontmatter muss ein YAML-Objekt enthalten")
    return raw, "\n".join(lines[end + 1:]).lstrip("\n")


def is_stable(path: Path, delay: float = 0.05) -> bool:
    try:
        first = path.stat()
        time.sleep(delay)
        second = path.stat()
    except OSError:
        return False
    return first.st_size == second.st_size and first.st_mtime_ns == second.st_mtime_ns


def _security_issue(path: Path, content: str) -> str | None:
    if path.name.lower() in {".env", ".env.local", "credentials.txt", "secrets.txt"}:
        return "Sensible Datei ist nicht zulässig"
    if "\x00" in content:
        return "Binärdateien sind nicht zulässig"
    for pattern in SECRET_PATTERNS:
        if pattern.search(content):
            return "Mögliche Zugangsdaten oder private Schlüssel erkannt"
    return None


def scan_inboxes(repo: Repository, target_id: str | None = None, *, stable: bool = True) -> ScanReport:
    report = ScanReport()
    hash_store = HashStore(repo.system_dir / "state" / "processed-hashes.json")
    roots = ((EntityType.SKILL, repo.skills_dir), (EntityType.AGENT, repo.agents_dir))
    for entity_type, base in roots:
        if not base.exists():
            continue
        for entity_dir in sorted(base.iterdir()):
            if not entity_dir.is_dir() or entity_dir.is_symlink() or (target_id and entity_dir.name != target_id):
                continue
            inbox = entity_dir / "prompts" / "inbox"
            if not inbox.exists():
                continue
            for path in sorted(inbox.rglob("*")):
                if not path.is_file() or path.is_symlink() or path.name.startswith("."):
                    continue
                if path.suffix.lower() not in repo.config.supported_extensions:
                    report.issues.append(ScanIssue(path, f"Nicht unterstützte Dateiendung: {path.suffix}", entity_type, entity_dir.name))
                    continue
                try:
                    size = path.stat().st_size
                except OSError as exc:
                    report.issues.append(ScanIssue(path, f"Datei konnte nicht gelesen werden: {exc}", entity_type, entity_dir.name))
                    continue
                if size > repo.config.max_file_size_bytes:
                    report.issues.append(ScanIssue(path, "Datei überschreitet die konfigurierte Maximalgröße", entity_type, entity_dir.name))
                    continue
                if stable and not is_stable(path, delay=min(repo.config.debounce_seconds, 0.2)):
                    report.issues.append(ScanIssue(path, "Datei ist noch nicht stabil geschrieben", entity_type, entity_dir.name))
                    continue
                try:
                    content = path.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError) as exc:
                    report.issues.append(ScanIssue(path, f"Datei ist keine gültige UTF-8-Textdatei: {exc}", entity_type, entity_dir.name))
                    continue
                if reason := _security_issue(path, content):
                    report.issues.append(ScanIssue(path, reason, entity_type, entity_dir.name))
                    continue
                try:
                    metadata, normalized = parse_prompt_frontmatter(content)
                except (ValueError, yaml.YAMLError) as exc:
                    report.issues.append(ScanIssue(path, str(exc), entity_type, entity_dir.name))
                    continue
                source_hash = sha256_file(path)
                report.records.append(PromptRecord(
                    source_file=path.resolve(), target_type=entity_type, target_id=entity_dir.name,
                    source_hash=source_hash, timestamp=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                    size_bytes=size, file_type=path.suffix.lower(), metadata=metadata, content=normalized,
                    duplicate=hash_store.contains(source_hash),
                ))
    return report
