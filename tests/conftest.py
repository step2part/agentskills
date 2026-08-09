from __future__ import annotations

from pathlib import Path

import yaml
import pytest

from skillrepo.config import DEFAULT_CONFIG, Repository, RepositoryConfig
from skillrepo.storage import ensure_layout


SECTIONS = [
    "Zweck", "Einsatzbereich", "Nicht enthalten", "Auslöser", "Voraussetzungen", "Eingaben",
    "Ausgaben", "Vorgehensweise", "Entscheidungsregeln", "Fehlerbehandlung", "Qualitätskriterien",
    "Sicherheits- und Einschränkungsregeln", "Beispiele", "Bekannte Grenzen", "Abhängigkeiten",
]


def make_repo(root: Path, *, provider: str = "mock", max_size: int = 1_048_576) -> Repository:
    root.mkdir(parents=True, exist_ok=True)
    config = yaml.safe_load(yaml.safe_dump(DEFAULT_CONFIG, sort_keys=False))
    config["provider"]["mode"] = provider
    config["processing"]["max_file_size_bytes"] = max_size
    (root / "config").mkdir(parents=True, exist_ok=True)
    (root / "config" / "skillrepo.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    ensure_layout(root)
    repo = Repository(root, RepositoryConfig.from_mapping(config), root / "config" / "skillrepo.yaml")
    repo.skills_dir.mkdir(parents=True, exist_ok=True)
    repo.agents_dir.mkdir(parents=True, exist_ok=True)
    return repo


def make_skill(repo: Repository, skill_id: str = "test-skill", *, version: str = "0.1.0", dependencies: list[str] | None = None, content: str | None = None) -> Path:
    target = repo.skills_dir / skill_id
    target.mkdir(parents=True, exist_ok=True)
    now = "2026-08-09T10:00:00Z"
    manifest = {"id": skill_id, "name": skill_id.title(), "type": "skill", "version": version, "status": "active", "summary": "Ein Test-Skill.", "tags": ["test"], "entrypoint": "SKILL.md", "dependencies": dependencies or [], "created_at": now, "updated_at": now}
    (target / "skill.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
    body = content or "\n".join([f"# {skill_id}", ""] + [f"## {section}\nInhalt {section}." for section in SECTIONS]) + "\n"
    (target / "SKILL.md").write_text(body, encoding="utf-8")
    (target / "CHANGELOG.md").write_text("# Änderungsverlauf\n\n## 0.1.0 – 2026-08-09\n\n- Erstellt.\n", encoding="utf-8")
    for relative in ("prompts/library", "prompts/inbox", "prompts/processed", "prompts/review", "prompts/rejected", "knowledge", "examples", "tests"):
        (target / relative).mkdir(parents=True, exist_ok=True)
    return target


def make_agent(repo: Repository, agent_id: str = "test-agent", skills: list[str] | None = None) -> Path:
    target = repo.agents_dir / agent_id
    target.mkdir(parents=True, exist_ok=True)
    now = "2026-08-09T10:00:00Z"
    manifest = {"id": agent_id, "name": agent_id.title(), "type": "agent", "version": "0.1.0", "status": "active", "summary": "Ein Test-Agent.", "tags": ["test"], "entrypoint": "AGENT.md", "dependencies": [], "skills": skills or [], "tools": [], "permissions": [], "created_at": now, "updated_at": now}
    (target / "agent.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True), encoding="utf-8")
    (target / "AGENT.md").write_text("# Test-Agent\n\n## Mission\nTesten.\n\n## Arbeitsablauf\nAusführen.\n\n## Sicherheitsregeln\nSicher bleiben.\n", encoding="utf-8")
    (target / "CHANGELOG.md").write_text("# Änderungsverlauf\n\n## 0.1.0 – 2026-08-09\n\n- Erstellt.\n", encoding="utf-8")
    for relative in ("prompts/library", "prompts/inbox", "prompts/processed", "prompts/review", "prompts/rejected", "knowledge", "workflows", "examples", "tests"):
        (target / relative).mkdir(parents=True, exist_ok=True)
    return target


@pytest.fixture
def repo(tmp_path: Path) -> Repository:
    return make_repo(tmp_path / "repo with spaces")
