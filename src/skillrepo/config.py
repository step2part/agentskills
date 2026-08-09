"""Konfiguration und Repository-Pfade."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .models import RiskLevel


DEFAULT_CONFIG: dict[str, Any] = {
    "repository": {"skills_path": "skills", "agents_path": "agents", "system_path": ".system"},
    "processing": {
        "supported_extensions": [".md", ".txt"],
        "max_file_size_bytes": 1_048_576,
        "auto_apply_max_risk": "low",
        "preserve_sources": True,
        "create_backups": True,
        "update_catalog": True,
        "run_tests_after_update": True,
    },
    "watcher": {"enabled": False, "debounce_seconds": 2, "polling_fallback_seconds": 5},
    "provider": {"mode": "ide", "command": None, "timeout_seconds": 300},
    "rendering": {"include_prompt_library": True, "include_examples": True, "include_processed_sources": False},
    "logging": {"level": "INFO", "retain_days": 30},
}


def _merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = value
    return result


@dataclass(slots=True)
class RepositoryConfig:
    skills_path: str = "skills"
    agents_path: str = "agents"
    system_path: str = ".system"
    supported_extensions: tuple[str, ...] = (".md", ".txt")
    max_file_size_bytes: int = 1_048_576
    auto_apply_max_risk: RiskLevel = RiskLevel.LOW
    preserve_sources: bool = True
    create_backups: bool = True
    update_catalog: bool = True
    run_tests_after_update: bool = True
    watcher_enabled: bool = False
    debounce_seconds: float = 2.0
    polling_fallback_seconds: float = 5.0
    provider_mode: str = "ide"
    provider_command: str | list[str] | None = None
    provider_timeout_seconds: int = 300
    include_prompt_library: bool = True
    include_examples: bool = True
    include_processed_sources: bool = False
    log_level: str = "INFO"
    retain_days: int = 30

    @classmethod
    def from_mapping(cls, data: dict[str, Any]) -> "RepositoryConfig":
        merged = _merge(DEFAULT_CONFIG, data)
        repository = merged["repository"]
        processing = merged["processing"]
        watcher = merged["watcher"]
        provider = merged["provider"]
        rendering = merged["rendering"]
        logging = merged["logging"]
        extensions = tuple(str(x).lower() for x in processing["supported_extensions"])
        if not extensions or any(not x.startswith(".") for x in extensions):
            raise ValueError("processing.supported_extensions muss Dateiendungen mit Punkt enthalten")
        try:
            risk = RiskLevel(str(processing["auto_apply_max_risk"]).lower())
        except ValueError as exc:
            raise ValueError("processing.auto_apply_max_risk muss low, medium oder high sein") from exc
        mode = str(provider["mode"]).lower()
        if mode not in {"ide", "mock", "command"}:
            raise ValueError("provider.mode muss ide, mock oder command sein")
        if mode == "command" and not provider.get("command"):
            raise ValueError("provider.command ist für den command-Provider erforderlich")
        max_size = int(processing["max_file_size_bytes"])
        if max_size <= 0:
            raise ValueError("processing.max_file_size_bytes muss positiv sein")
        return cls(
            skills_path=str(repository["skills_path"]),
            agents_path=str(repository["agents_path"]),
            system_path=str(repository["system_path"]),
            supported_extensions=extensions,
            max_file_size_bytes=max_size,
            auto_apply_max_risk=risk,
            preserve_sources=bool(processing["preserve_sources"]),
            create_backups=bool(processing["create_backups"]),
            update_catalog=bool(processing["update_catalog"]),
            run_tests_after_update=bool(processing["run_tests_after_update"]),
            watcher_enabled=bool(watcher["enabled"]),
            debounce_seconds=float(watcher["debounce_seconds"]),
            polling_fallback_seconds=float(watcher["polling_fallback_seconds"]),
            provider_mode=mode,
            provider_command=provider.get("command"),
            provider_timeout_seconds=int(provider["timeout_seconds"]),
            include_prompt_library=bool(rendering["include_prompt_library"]),
            include_examples=bool(rendering["include_examples"]),
            include_processed_sources=bool(rendering["include_processed_sources"]),
            log_level=str(logging["level"]),
            retain_days=int(logging["retain_days"]),
        )


@dataclass(slots=True)
class Repository:
    root: Path
    config: RepositoryConfig
    config_file: Path

    @property
    def skills_dir(self) -> Path:
        return self.safe_path(self.config.skills_path)

    @property
    def agents_dir(self) -> Path:
        return self.safe_path(self.config.agents_path)

    @property
    def system_dir(self) -> Path:
        return self.safe_path(self.config.system_path)

    def safe_path(self, relative: str | Path) -> Path:
        path = Path(relative)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError(f"Pfad außerhalb des Repositorys ist nicht erlaubt: {relative}")
        resolved = (self.root / path).resolve()
        if not resolved.is_relative_to(self.root.resolve()):
            raise ValueError(f"Pfad außerhalb des Repositorys ist nicht erlaubt: {relative}")
        return resolved

    def entity_dir(self, entity_type: str, entity_id: str) -> Path:
        base = self.skills_dir if entity_type == "skill" else self.agents_dir
        return self.safe_path(base.relative_to(self.root) / entity_id)


def discover_root(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / "config" / "skillrepo.yaml").exists() or (
            candidate / "pyproject.toml"
        ).exists() and (candidate / "src" / "skillrepo").exists():
            return candidate
    return current


def load_repository(root: Path | None = None, *, create: bool = False) -> Repository:
    repo_root = (root or discover_root()).resolve()
    config_file = repo_root / "config" / "skillrepo.yaml"
    if not config_file.exists():
        if not create:
            raise FileNotFoundError(f"Konfiguration nicht gefunden: {config_file}")
        data: dict[str, Any] = DEFAULT_CONFIG
    else:
        with config_file.open("r", encoding="utf-8") as handle:
            loaded = yaml.safe_load(handle) or {}
        if not isinstance(loaded, dict):
            raise ValueError("skillrepo.yaml muss ein YAML-Objekt enthalten")
        data = loaded
        _reject_secret_keys(data)
    config = RepositoryConfig.from_mapping(data)
    return Repository(repo_root, config, config_file)


def _reject_secret_keys(data: dict[str, Any]) -> None:
    forbidden = ("password", "passwd", "secret", "token", "api_key", "apikey", "private_key", "credential")
    def walk(value: Any, path: str = "") -> None:
        if isinstance(value, dict):
            for key, child in value.items():
                key_text = str(key).lower()
                if any(part in key_text for part in forbidden):
                    raise ValueError(f"Geheimnis- oder Zugangsdatenfeld in Konfiguration nicht erlaubt: {path + key_text}")
                walk(child, path + key_text + ".")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, path + f"{index}.")
    walk(data)


def write_default_config(config_file: Path) -> None:
    config_file.parent.mkdir(parents=True, exist_ok=True)
    if not config_file.exists():
        with config_file.open("w", encoding="utf-8", newline="\n") as handle:
            yaml.safe_dump(DEFAULT_CONFIG, handle, sort_keys=False, allow_unicode=True)
