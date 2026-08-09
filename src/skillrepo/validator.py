"""Validierung von Manifesten, Einstiegspunkten und Abhängigkeiten."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from .config import Repository
from .models import EntityStatus, EntityType, Manifest

ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")


class ManifestError(ValueError):
    """Fehler in einem Manifest oder dessen Zielordner."""


def validate_id(value: str) -> bool:
    return bool(ID_PATTERN.fullmatch(value))


def _as_list(data: Any, field_name: str) -> list[str]:
    if data is None:
        return []
    if not isinstance(data, list) or any(not isinstance(item, str) for item in data):
        raise ManifestError(f"Feld {field_name} muss eine Liste von Zeichenketten sein")
    return list(data)


def load_manifest(entity_dir: Path, expected_type: EntityType | None = None) -> Manifest:
    manifest_name = "skill.yaml" if expected_type is EntityType.SKILL else "agent.yaml"
    if expected_type is None:
        if (entity_dir / "skill.yaml").exists():
            manifest_name = "skill.yaml"
            expected_type = EntityType.SKILL
        elif (entity_dir / "agent.yaml").exists():
            manifest_name = "agent.yaml"
            expected_type = EntityType.AGENT
        else:
            raise ManifestError(f"Manifest fehlt in {entity_dir}")
    manifest_path = entity_dir / manifest_name
    if not manifest_path.is_file():
        raise ManifestError(f"Manifest fehlt: {manifest_path}")
    if manifest_path.is_symlink():
        raise ManifestError(f"Symlink als Manifest ist nicht zulässig: {manifest_path}")
    try:
        with manifest_path.open("r", encoding="utf-8") as handle:
            raw = yaml.safe_load(handle) or {}
    except yaml.YAMLError as exc:
        raise ManifestError(f"Fehlerhaftes YAML in {manifest_path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ManifestError(f"Manifest muss ein YAML-Objekt enthalten: {manifest_path}")
    required = ["id", "name", "type", "version", "status", "summary", "entrypoint", "created_at", "updated_at"]
    missing = [field for field in required if field not in raw]
    if missing:
        raise ManifestError(f"Fehlende Manifest-Felder in {manifest_path}: {', '.join(missing)}")
    values = {key: str(raw[key]) for key in required}
    if expected_type is not None and values["type"] != expected_type.value:
        raise ManifestError(f"Manifest-Typ stimmt nicht: {manifest_path}")
    try:
        entity_type = EntityType(values["type"])
        status = EntityStatus(values["status"])
    except ValueError as exc:
        raise ManifestError(f"Ungültiger type- oder status-Wert in {manifest_path}") from exc
    if not validate_id(values["id"]):
        raise ManifestError(f"Ungültige ID in {manifest_path}: {values['id']}")
    if values["id"] != entity_dir.name:
        raise ManifestError(f"Ordnername und Manifest-ID stimmen nicht überein: {entity_dir.name}")
    if not VERSION_PATTERN.fullmatch(values["version"]):
        raise ManifestError(f"Ungültige Semantic-Version in {manifest_path}: {values['version']}")
    if not values["summary"].strip():
        raise ManifestError(f"summary darf nicht leer sein: {manifest_path}")
    entrypoint = entity_dir / values["entrypoint"]
    if Path(values["entrypoint"]).is_absolute() or ".." in Path(values["entrypoint"]).parts:
        raise ManifestError(f"Unsicherer Einstiegspunkt in {manifest_path}")
    if entrypoint.is_symlink():
        raise ManifestError(f"Symlink als Einstiegspunkt ist nicht zulässig: {entrypoint}")
    if not entrypoint.is_file():
        raise ManifestError(f"Einstiegspunkt fehlt: {entrypoint}")
    dependencies = _as_list(raw.get("dependencies"), "dependencies")
    tags = _as_list(raw.get("tags"), "tags")
    skills = _as_list(raw.get("skills"), "skills")
    tools = _as_list(raw.get("tools"), "tools")
    permissions = _as_list(raw.get("permissions"), "permissions")
    if entity_type is EntityType.SKILL and (skills or tools or permissions):
        raise ManifestError(f"Skill-Manifeste dürfen skills/tools/permissions nicht verwenden: {manifest_path}")
    return Manifest(
        id=values["id"], name=values["name"], type=entity_type, version=values["version"], status=status,
        summary=values["summary"], tags=tags, entrypoint=values["entrypoint"], dependencies=dependencies,
        created_at=values["created_at"], updated_at=values["updated_at"], path=entity_dir.resolve(),
        skills=skills, tools=tools, permissions=permissions, raw=raw,
    )


def validate_entity(entity_dir: Path, expected_type: EntityType | None = None) -> list[str]:
    try:
        load_manifest(entity_dir, expected_type)
    except (ManifestError, OSError) as exc:
        return [str(exc)]
    return []


def discover_manifests(repo: Repository) -> list[Manifest]:
    manifests: list[Manifest] = []
    for entity_type, base in ((EntityType.SKILL, repo.skills_dir), (EntityType.AGENT, repo.agents_dir)):
        if not base.exists():
            continue
        for child in sorted(base.iterdir()):
            if not child.is_dir() or child.is_symlink():
                continue
            if not ((child / "skill.yaml").exists() or (child / "agent.yaml").exists()):
                continue
            manifests.append(load_manifest(child, entity_type))
    return manifests


def validate_repository(repo: Repository) -> list[str]:
    errors: list[str] = []
    manifests: list[Manifest] = []
    for entity_type, base in ((EntityType.SKILL, repo.skills_dir), (EntityType.AGENT, repo.agents_dir)):
        if not base.exists():
            continue
        for child in sorted(base.iterdir()):
            if not child.is_dir() or child.is_symlink():
                continue
            if not ((child / "skill.yaml").exists() or (child / "agent.yaml").exists()):
                continue
            try:
                manifests.append(load_manifest(child, entity_type))
            except ManifestError as exc:
                errors.append(str(exc))
    by_id: dict[str, Manifest] = {}
    for manifest in manifests:
        if manifest.id in by_id:
            errors.append(f"Doppelte ID: {manifest.id}")
        by_id[manifest.id] = manifest
    for manifest in manifests:
        refs = list(manifest.dependencies) + (list(manifest.skills) if manifest.type is EntityType.AGENT else [])
        for reference in refs:
            if reference not in by_id:
                errors.append(f"{manifest.id}: unbekannte Abhängigkeit oder Skill-Referenz: {reference}")
    graph: dict[str, list[str]] = {
        manifest.id: list(manifest.dependencies) + list(manifest.skills) for manifest in manifests
    }
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, trail: list[str]) -> None:
        if node in visiting:
            cycle = " → ".join(trail + [node])
            errors.append(f"Zyklische Abhängigkeit: {cycle}")
            return
        if node in visited:
            return
        visiting.add(node)
        for child in graph.get(node, []):
            visit(child, trail + [node])
        visiting.remove(node)
        visited.add(node)

    for node in graph:
        visit(node, [])
    return sorted(set(errors))
