"""Maschinen- und menschenlesbaren Katalog erzeugen."""

from __future__ import annotations

from pathlib import Path

import yaml

from .config import Repository
from .storage import atomic_write_text
from .validator import discover_manifests, validate_repository


def build_catalog(repo: Repository) -> dict:
    manifests = discover_manifests(repo)
    entries = []
    for manifest in sorted(manifests, key=lambda item: (item.type.value, item.id)):
        relative = manifest.path.relative_to(repo.root).as_posix()
        entry = manifest.to_dict(relative)
        if manifest.type.value == "agent":
            entry["skills"] = manifest.skills
        entries.append(entry)
    return {"version": 1, "generated_at": _now(), "entries": entries}


def _now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def write_catalog(repo: Repository) -> tuple[Path, Path]:
    errors = validate_repository(repo)
    if errors:
        raise ValueError("Katalog kann wegen Validierungsfehlern nicht erzeugt werden: " + "; ".join(errors))
    catalog = build_catalog(repo)
    yaml_path = repo.root / "catalog.yaml"
    md_path = repo.root / "CATALOG.md"
    atomic_write_text(yaml_path, yaml.safe_dump(catalog, sort_keys=False, allow_unicode=True))
    lines = ["# Katalog", "", f"Generiert: `{catalog['generated_at']}`", "", "| Typ | ID | Name | Version | Status | Abhängigkeiten | Pfad |", "|---|---|---|---|---|---|---|"]
    for item in catalog["entries"]:
        dependencies = list(item.get("dependencies", []))
        dependencies += list(item.get("skills", []))
        lines.append("| {type} | `{id}` | {name} | `{version}` | {status} | {deps} | `{path}` |".format(
            type=item["type"], id=item["id"], name=item["name"], version=item["version"],
            status=item["status"], deps=", ".join(f"`{dep}`" for dep in dependencies) or "–", path=item["path"],
        ))
    lines += ["", "## Verwendung", "", "Der Katalog wird mit `python -m skillrepo rebuild-catalog` neu erzeugt."]
    atomic_write_text(md_path, "\n".join(lines) + "\n")
    return yaml_path, md_path
