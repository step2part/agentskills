"""Konsolidierte Markdown-Ausgabe für Skills und Agents."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .config import Repository
from .storage import atomic_write_text
from .validator import load_manifest


def _content_files(directory: Path, include: bool) -> list[Path]:
    if not include or not directory.exists():
        return []
    return [p for p in sorted(directory.rglob("*")) if p.is_file() and not p.is_symlink() and p.suffix.lower() in {".md", ".txt"}]


def _compact(text: str) -> str:
    keep = {"Zweck", "Mission", "Eingaben", "Ausgaben", "Vorgehensweise", "Arbeitsablauf", "Entscheidungsregeln", "Qualitätskriterien", "Qualitätsprüfungen", "Sicherheitsregeln", "Sicherheits- und Einschränkungsregeln", "Bekannte Grenzen", "Übergabe und Abschluss"}
    lines = text.splitlines()
    output: list[str] = []
    active = True
    for line in lines:
        if line.startswith("## "):
            active = line[3:].strip() in keep
        if active:
            output.append(line)
    return "\n".join(output).strip() + "\n"


def render_entity(repo: Repository, entity_type: str, entity_id: str, *, compact: bool = False) -> str:
    target = repo.entity_dir(entity_type, entity_id)
    manifest = load_manifest(target)
    seen: set[str] = set()
    sections: list[str] = [f"# Konsolidierter {entity_type}: {manifest.name}", "", f"- ID: `{manifest.id}`", f"- Version: `{manifest.version}`", f"- Status: `{manifest.status.value}`", ""]

    def add_file(path: Path, label: str) -> None:
        content = path.read_text(encoding="utf-8")
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if digest in seen:
            return
        seen.add(digest)
        sections.extend([f"\n---\n\n## {label}\n", content.rstrip(), ""])

    add_file(target / manifest.entrypoint, f"{manifest.id}: {manifest.entrypoint}")
    if entity_type == "agent":
        for skill_id in manifest.skills:
            skill_dir = repo.entity_dir("skill", skill_id)
            skill_manifest = load_manifest(skill_dir)
            add_file(skill_dir / skill_manifest.entrypoint, f"Referenzierter Skill: {skill_id}")
    if repo.config.include_prompt_library:
        for path in _content_files(target / "prompts" / "library", True):
            add_file(path, f"Prompt-Bibliothek: {path.relative_to(target).as_posix()}")
    for directory, enabled, label in (("knowledge", True, "Wissen"), ("workflows", entity_type == "agent", "Workflow"), ("examples", repo.config.include_examples, "Beispiel")):
        for path in _content_files(target / directory, enabled):
            add_file(path, f"{label}: {path.relative_to(target).as_posix()}")
    result = "\n".join(sections).strip() + "\n"
    return _compact(result) if compact else result


def write_render(repo: Repository, entity_type: str, entity_id: str, output: Path, *, compact: bool = False) -> Path:
    destination = output if output.is_absolute() else repo.root / output
    if not destination.resolve().is_relative_to(repo.root.resolve()):
        raise ValueError("Render-Ausgabe muss innerhalb des Repositorys liegen")
    atomic_write_text(destination, render_entity(repo, entity_type, entity_id, compact=compact))
    return destination
