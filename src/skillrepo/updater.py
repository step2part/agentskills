"""Gezielte, atomare Anwendung von Vorschlägen mit Rollback."""

from __future__ import annotations

import difflib
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import yaml

from .catalog import write_catalog
from .config import Repository
from .models import Manifest, Proposal
from .proposals import validate_proposal
from .storage import atomic_write_text, backup_file, restore_backup
from .validator import load_manifest, validate_entity


def _timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def bump_version(version: str, level: str) -> str:
    major, minor, patch = (int(part) for part in version.split("."))
    if level == "major":
        return f"{major + 1}.0.0"
    if level == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def _update_section(text: str, section: str, content: str, action: str = "append") -> str:
    heading = section.strip()
    if not heading.startswith("## "):
        heading = f"## {heading}"
    pattern = re.compile(rf"(?ms)^{re.escape(heading)}\s*$\n?(.*?)(?=^##\s|\Z)")
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Stabiler Zielabschnitt nicht gefunden: {heading}")
    old_body = match.group(1).rstrip()
    new_body = content.strip() if action == "replace" else (old_body + "\n\n" + content.strip()).strip()
    if content.strip() in old_body:
        return text
    replacement = f"{heading}\n\n{new_body}\n\n"
    return text[:match.start()] + replacement + text[match.end():].lstrip("\n")


def _update_manifest(path: Path, new_version: str) -> None:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    data["version"] = new_version
    data["updated_at"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    atomic_write_text(path, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def _update_changelog(path: Path, version: str, summary: str) -> None:
    previous = path.read_text(encoding="utf-8") if path.exists() else "# Änderungsverlauf\n"
    date = datetime.now(timezone.utc).date().isoformat()
    entry = f"\n## {version} – {date}\n\n- {summary}\n"
    atomic_write_text(path, previous.rstrip() + "\n" + entry)


def run_target_tests(manifest: Manifest, timeout_seconds: int = 300) -> tuple[bool, str]:
    test_dir = manifest.path / "tests"
    if not test_dir.exists() or not any(path.suffix == ".py" for path in test_dir.rglob("*.py")):
        return True, "Keine Python-Tests im Zielordner vorhanden."
    try:
        result = subprocess.run([sys.executable, "-m", "pytest", str(test_dir), "-q"], capture_output=True, text=True, shell=False, timeout=timeout_seconds, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"Zieltests konnten nicht ausgeführt werden: {exc}"
    output = (result.stdout + "\n" + result.stderr).strip()
    return result.returncode == 0, output[-2000:]


def apply_proposal(repo: Repository, manifest: Manifest, proposal: Proposal, test_runner: Callable[[], tuple[bool, str]] | None = None) -> tuple[str, list[Path], Path | None]:
    errors = validate_proposal(proposal)
    if errors:
        raise ValueError("Ungültiger Änderungsvorschlag: " + "; ".join(errors))
    if proposal.target_id != manifest.id or proposal.target_type is not manifest.type:
        raise ValueError("Vorschlag und Zielmanifest stimmen nicht überein")
    backup_root = repo.system_dir / "backups" / _timestamp() / manifest.type.value / manifest.id
    changed: list[Path] = []
    before: dict[Path, str] = {}
    try:
        for change in proposal.proposed_changes:
            relative = Path(str(change["path"]))
            destination = (manifest.path / relative).resolve()
            if not destination.is_relative_to(manifest.path.resolve()):
                raise ValueError(f"Änderung liegt außerhalb des Zielordners: {relative}")
            if destination.name not in {manifest.entrypoint, "CHANGELOG.md"} and not any(
                part in {"prompts", "knowledge", "examples", "tests"} for part in relative.parts
            ):
                raise ValueError(f"Änderung an diesem Pfad ist nicht erlaubt: {relative}")
            if not destination.exists():
                raise ValueError(f"Änderungsdatei fehlt: {destination}")
            backup_file(destination, backup_root, repo.root)
            original = destination.read_text(encoding="utf-8")
            before[destination] = original
            updated = _update_section(original, str(change["section"]), str(change["content"]), str(change.get("action", "append")))
            if updated != original:
                atomic_write_text(destination, updated)
                changed.append(destination)
        new_version = bump_version(manifest.version, proposal.recommended_version_bump)
        manifest_file = manifest.path / ("skill.yaml" if manifest.type.value == "skill" else "agent.yaml")
        backup_file(manifest_file, backup_root, repo.root)
        _update_manifest(manifest_file, new_version)
        changed.append(manifest_file)
        changelog = manifest.path / "CHANGELOG.md"
        backup_file(changelog, backup_root, repo.root)
        _update_changelog(changelog, new_version, proposal.summary)
        changed.append(changelog)
        validation = validate_entity(manifest.path, manifest.type)
        if validation:
            raise ValueError("Validierung nach Änderung fehlgeschlagen: " + "; ".join(validation))
        if test_runner is not None:
            tests_ok, test_output = test_runner()
            if not tests_ok:
                raise ValueError(f"Zieltests fehlgeschlagen: {test_output}")
        if repo.config.update_catalog:
            backup_file(repo.root / "catalog.yaml", backup_root, repo.root)
            backup_file(repo.root / "CATALOG.md", backup_root, repo.root)
            write_catalog(repo)
        diff_parts: list[str] = []
        for path in before:
            after = path.read_text(encoding="utf-8")
            diff_parts.extend(difflib.unified_diff(before[path].splitlines(True), after.splitlines(True), fromfile=str(path), tofile=str(path)))
        return "".join(diff_parts), changed, backup_root if repo.config.create_backups else None
    except Exception:
        restore_backup(backup_root, repo.root)
        raise
