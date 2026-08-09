"""Click-basierte CLI für das Skill- und Agent-Repository."""

from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path

import click
import yaml

from .analyzer import process_all
from .catalog import build_catalog, write_catalog
from .config import DEFAULT_CONFIG, discover_root, load_repository, write_default_config
from .models import EntityType
from .renderer import render_entity, write_render
from .scanner import scan_inboxes
from .storage import atomic_write_text, ensure_layout
from .validator import discover_manifests, validate_entity, validate_repository, validate_id
from .watcher import watch as run_watch


def _repo(ctx: click.Context):
    try:
        return load_repository(ctx.obj)
    except (FileNotFoundError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc


def _json_or_echo(value, as_json: bool) -> None:
    if as_json:
        click.echo(json.dumps(value, ensure_ascii=False, indent=2, default=str))
    else:
        click.echo(value)


@click.group()
@click.option("--root", type=click.Path(file_okay=False, path_type=Path), default=None, help="Repository-Stammverzeichnis.")
@click.pass_context
def main(ctx: click.Context, root: Path | None) -> None:
    """Zentrale dateibasierte Verwaltung von Skills und Agents."""
    ctx.ensure_object(dict)
    ctx.obj = (root or discover_root()).resolve()


@main.command()
@click.option("--json", "as_json", is_flag=True, help="Ergebnis als JSON ausgeben.")
@click.pass_context
def init(ctx: click.Context, as_json: bool) -> None:
    """Repository-Struktur und Standardkonfiguration anlegen."""
    root = ctx.obj
    config_file = root / "config" / "skillrepo.yaml"
    write_default_config(config_file)
    repo = load_repository(root, create=True)
    ensure_layout(root)
    for base in (repo.skills_dir, repo.agents_dir):
        base.mkdir(parents=True, exist_ok=True)
    if not (root / "catalog.yaml").exists():
        write_catalog(repo)
    result = {"root": str(root), "config": str(config_file), "status": "initialisiert"}
    _json_or_echo(result, as_json)


@main.group()
def new() -> None:
    """Neuen Skill oder Agent aus der Vorlage erstellen."""


def _copy_template(root: Path, kind: str, entity_id: str) -> Path:
    if not validate_id(entity_id):
        raise click.ClickException("ID darf nur Kleinbuchstaben, Zahlen und einzelne Bindestriche enthalten.")
    repo = load_repository(root)
    target = repo.entity_dir(kind, entity_id)
    if target.exists():
        raise click.ClickException(f"Ziel existiert bereits: {target}")
    source = root / "templates" / kind
    if not source.exists():
        raise click.ClickException(f"Vorlage fehlt: {source}")
    shutil.copytree(source, target)
    manifest_name = "skill.yaml" if kind == "skill" else "agent.yaml"
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    data = {
        "id": entity_id, "name": entity_id.replace("-", " ").title(), "type": kind,
        "version": "0.1.0", "status": "draft", "summary": "Neue wiederverwendbare Komponente.",
        "tags": [], "entrypoint": "SKILL.md" if kind == "skill" else "AGENT.md", "dependencies": [],
        "created_at": now, "updated_at": now,
    }
    if kind == "agent":
        data.update({"skills": [], "tools": [], "permissions": []})
    atomic_write_text(target / manifest_name, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    for path in target.rglob("*.md"):
        text = path.read_text(encoding="utf-8").replace("replace-with-skill-name", entity_id).replace("replace-with-agent-id", entity_id)
        atomic_write_text(path, text)
    return target


@new.command("skill")
@click.argument("entity_id")
@click.pass_context
def new_skill(ctx: click.Context, entity_id: str) -> None:
    """Neuen Skill erstellen."""
    target = _copy_template(ctx.obj, "skill", entity_id)
    click.echo(f"Skill erstellt: {target}")


@new.command("agent")
@click.argument("entity_id")
@click.pass_context
def new_agent(ctx: click.Context, entity_id: str) -> None:
    """Neuen Agent erstellen."""
    target = _copy_template(ctx.obj, "agent", entity_id)
    click.echo(f"Agent erstellt: {target}")


@main.command("list")
@click.option("--type", "entity_type", type=click.Choice(["skill", "agent"]), default=None)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
def list_entities(ctx: click.Context, entity_type: str | None, as_json: bool) -> None:
    """Skills und Agents aus dem Katalog anzeigen."""
    repo = _repo(ctx)
    entries = build_catalog(repo)["entries"]
    if entity_type:
        entries = [entry for entry in entries if entry["type"] == entity_type]
    if as_json:
        _json_or_echo(entries, True)
        return
    for entry in entries:
        click.echo(f"{entry['type']:5} {entry['id']:30} {entry['version']:7} {entry['status']:10} {entry['summary']}")
    if not entries:
        click.echo("Keine Einträge gefunden.")


@main.command()
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
def status(ctx: click.Context, as_json: bool) -> None:
    """Inbox- und Repository-Status anzeigen."""
    repo = _repo(ctx)
    report = scan_inboxes(repo)
    manifests = discover_manifests(repo)
    result = {"root": str(repo.root), "skills": sum(m.type is EntityType.SKILL for m in manifests), "agents": sum(m.type is EntityType.AGENT for m in manifests), "pending": len(report.records), "issues": [f"{i.path}: {i.reason}" for i in report.issues]}
    if as_json:
        _json_or_echo(result, True)
    else:
        click.echo(f"Skills: {result['skills']} | Agents: {result['agents']} | Inbox: {result['pending']} | Hinweise: {len(result['issues'])}")
        for issue in result["issues"]:
            click.echo(f"  - {issue}")


@main.command()
@click.option("--target", "target_id", default=None)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
def scan(ctx: click.Context, target_id: str | None, as_json: bool) -> None:
    """Inbox-Dateien erkennen und sicherheitsseitig prüfen."""
    repo = _repo(ctx)
    report = scan_inboxes(repo, target_id)
    result = {"records": [record.to_dict(repo.root) for record in report.records], "issues": [{"path": str(issue.path), "reason": issue.reason} for issue in report.issues]}
    if as_json:
        _json_or_echo(result, True)
    else:
        for record in report.records:
            click.echo(f"{record.target_type.value}/{record.target_id}: {record.source_file.name} ({record.source_hash[:12]})")
        for issue in report.issues:
            click.echo(f"WARNUNG {issue.path}: {issue.reason}")


@main.command()
@click.option("--all", "process_everything", is_flag=True)
@click.option("--target", "target_id", default=None)
@click.option("--dry-run", is_flag=True)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
def process(ctx: click.Context, process_everything: bool, target_id: str | None, dry_run: bool, as_json: bool) -> None:
    """Eingänge analysieren und freigegebene Änderungen anwenden."""
    if not process_everything and not target_id:
        raise click.ClickException("Verwende --all oder --target <id>.")
    repo = _repo(ctx)
    results = process_all(repo, target_id=target_id, dry_run=dry_run)
    data = [{"source_file": result.source_file, "decision": result.decision, "message": result.message, "proposal_json": result.proposal_json, "proposal_markdown": result.proposal_markdown, "archive_path": result.archive_path} for result in results]
    if as_json:
        _json_or_echo(data, True)
    else:
        for result in results:
            click.echo(f"{result.decision}: {result.source_file} – {result.message}")


@main.command()
@click.pass_context
def validate(ctx: click.Context) -> None:
    """Alle Manifeste, Einstiegspunkte und Abhängigkeiten validieren."""
    repo = _repo(ctx)
    errors = validate_repository(repo)
    if errors:
        for error in errors:
            click.echo(f"FEHLER: {error}", err=True)
        raise click.exceptions.Exit(1)
    click.echo("Repository ist gültig.")


@main.command("rebuild-catalog")
@click.pass_context
def rebuild_catalog(ctx: click.Context) -> None:
    """catalog.yaml und CATALOG.md neu erzeugen."""
    repo = _repo(ctx)
    yaml_path, md_path = write_catalog(repo)
    click.echo(f"Katalog aktualisiert: {yaml_path}, {md_path}")


@main.group()
def render() -> None:
    """Skills und Agents als konsolidiertes Markdown ausgeben."""


def _render(kind: str, ctx: click.Context, entity_id: str, output: Path | None, compact: bool) -> None:
    repo = _repo(ctx)
    if output:
        destination = write_render(repo, kind, entity_id, output, compact=compact)
        click.echo(f"Render-Ausgabe geschrieben: {destination}")
    else:
        click.echo(render_entity(repo, kind, entity_id, compact=compact))


@render.command("skill")
@click.argument("entity_id")
@click.option("--output", type=click.Path(path_type=Path), default=None)
@click.option("--compact", is_flag=True)
@click.pass_context
def render_skill(ctx: click.Context, entity_id: str, output: Path | None, compact: bool) -> None:
    """Skill rendern."""
    _render("skill", ctx, entity_id, output, compact)


@render.command("agent")
@click.argument("entity_id")
@click.option("--output", type=click.Path(path_type=Path), default=None)
@click.option("--compact", is_flag=True)
@click.pass_context
def render_agent(ctx: click.Context, entity_id: str, output: Path | None, compact: bool) -> None:
    """Agent mit referenzierten Skills rendern."""
    _render("agent", ctx, entity_id, output, compact)


@main.command()
@click.argument("kind", type=click.Choice(["skill", "agent"]))
@click.argument("entity_id")
@click.option("--file", "source_file", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--source-project", default=None)
@click.option("--title", default=None)
@click.pass_context
def feedback(ctx: click.Context, kind: str, entity_id: str, source_file: Path, source_project: str | None, title: str | None) -> None:
    """Erkenntnis sicher in den passenden Inbox-Ordner kopieren."""
    repo = _repo(ctx)
    target = repo.entity_dir(kind, entity_id)
    errors = validate_entity(target, EntityType(kind))
    if errors:
        raise click.ClickException("Ziel ist ungültig: " + "; ".join(errors))
    if source_file.suffix.lower() not in repo.config.supported_extensions:
        raise click.ClickException("Dateiendung wird nicht unterstützt.")
    if source_file.is_symlink():
        raise click.ClickException("Symlinks als Feedback-Quelle werden nicht unterstützt.")
    content = source_file.read_text(encoding="utf-8")
    if content.startswith("---"):
        final = content
    else:
        metadata = {"title": title or source_file.stem, "source_project": source_project, "change_type": "unknown"}
        metadata = {key: value for key, value in metadata.items() if value}
        final = "---\n" + yaml.safe_dump(metadata, sort_keys=False, allow_unicode=True) + "---\n\n" + content
    slug = source_file.stem.lower().replace(" ", "-")
    destination = target / "prompts" / "inbox" / f"{datetime.now().strftime('%Y-%m-%d')}-{slug}{source_file.suffix.lower()}"
    counter = 2
    while destination.exists():
        destination = target / "prompts" / "inbox" / f"{datetime.now().strftime('%Y-%m-%d')}-{slug}-{counter}{source_file.suffix.lower()}"
        counter += 1
    atomic_write_text(destination, final)
    click.echo(f"Feedback übernommen: {destination}")


@main.command()
@click.pass_context
def watch(ctx: click.Context) -> None:
    """Inbox-Ordner kontinuierlich überwachen."""
    repo = _repo(ctx)
    logging.basicConfig(level=getattr(logging, repo.config.log_level.upper(), logging.INFO), format="%(asctime)s %(levelname)s %(message)s")
    run_watch(repo)
