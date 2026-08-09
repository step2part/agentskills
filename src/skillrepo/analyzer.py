"""Kontextaufbau, Provider-Auswahl und Verarbeitung einer Inbox-Datei."""

from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path

from .config import Repository
from .models import AnalysisRequest, EntityType, ProcessingDecision, ProcessingResult, Proposal, RiskLevel
from .proposals import save_proposal, validate_proposal
from .scanner import HashStore, PromptRecord
from .storage import atomic_write_text, move_within
from .updater import apply_proposal, run_target_tests
from .validator import load_manifest
from .providers.base import ProviderError
from .providers.command import CommandProvider
from .providers.ide import IdeProvider
from .providers.mock import MockProvider

LOGGER = logging.getLogger(__name__)


def _read_files(directory: Path, suffixes: tuple[str, ...] = (".md", ".txt"), limit: int = 30) -> list[str]:
    if not directory.exists():
        return []
    values: list[str] = []
    for path in sorted(directory.rglob("*")):
        if len(values) >= limit or not path.is_file() or path.is_symlink() or path.suffix.lower() not in suffixes:
            continue
        try:
            values.append(f"## Datei: {path.relative_to(directory).as_posix()}\n\n{path.read_text(encoding='utf-8')}")
        except (OSError, UnicodeDecodeError):
            continue
    return values


def build_request(repo: Repository, record: PromptRecord) -> AnalysisRequest:
    target = repo.entity_dir(record.target_type.value, record.target_id)
    manifest = load_manifest(target, record.target_type)
    target_content = (target / manifest.entrypoint).read_text(encoding="utf-8")
    return AnalysisRequest(
        record=record, manifest=manifest, target_content=target_content,
        changelog=(target / "CHANGELOG.md").read_text(encoding="utf-8") if (target / "CHANGELOG.md").exists() else "",
        prompt_library=_read_files(target / "prompts" / "library"),
        knowledge=_read_files(target / "knowledge"), examples=_read_files(target / "examples"),
        tests=_read_files(target / "tests"), referenced_skills=manifest.skills,
    )


def provider_for(repo: Repository):
    mode = repo.config.provider_mode
    if mode == "mock":
        return MockProvider()
    if mode == "command":
        return CommandProvider(repo.config.provider_command or [], repo.config.provider_timeout_seconds)
    return IdeProvider()


def _report_path(repo: Repository, record: PromptRecord) -> Path:
    return repo.system_dir / "logs" / f"{record.target_type.value}-{record.target_id}-{record.source_hash[:12]}.json"


def _archive_source(repo: Repository, record: PromptRecord, proposal: Proposal, diff: str, status: str) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")
    slug = Path(record.source_file).stem.lower().replace(" ", "-")[:50]
    target = repo.entity_dir(record.target_type.value, record.target_id)
    parent_name = "processed" if status == "processed" else status
    archive = target / "prompts" / parent_name / f"{timestamp}-{slug}"
    archive.mkdir(parents=True, exist_ok=True)
    shutil.copy2(record.source_file, archive / Path(record.source_file).name)
    atomic_write_text(archive / "report.md", f"# Verarbeitung\n\n- Status: `{status}`\n- SHA-256: `{record.source_hash}`\n- Entscheidung: `{proposal.processing_decision.value}`\n\n## Zusammenfassung\n\n{proposal.summary}\n\n## Begründung\n\n{proposal.reasoning_summary}\n")
    atomic_write_text(archive / "proposal.json", json.dumps(proposal.to_dict(), ensure_ascii=False, indent=2) + "\n")
    atomic_write_text(archive / "applied-diff.patch", diff or "# Keine Änderung angewendet\n")
    move_within(record.source_file, archive / Path(record.source_file).name, repo.root) if status != "processed" else record.source_file.unlink()
    return archive


def _route(repo: Repository, record: PromptRecord, proposal: Proposal, status: str) -> Path:
    target = repo.entity_dir(record.target_type.value, record.target_id)
    destination = target / "prompts" / status / Path(record.source_file).name
    destination.parent.mkdir(parents=True, exist_ok=True)
    move_within(record.source_file, destination, repo.root)
    return destination


def process_record(repo: Repository, record: PromptRecord, *, dry_run: bool = False) -> ProcessingResult:
    if record.duplicate:
        return ProcessingResult(str(record.source_file), "duplicate", "Eingabe wurde anhand des SHA-256-Hashes bereits verarbeitet.")
    try:
        request = build_request(repo, record)
        proposal = provider_for(repo).analyze(request)
    except (ProviderError, ValueError, OSError) as exc:
        LOGGER.exception("Analyse fehlgeschlagen")
        return ProcessingResult(str(record.source_file), "error", str(exc))
    proposal_json, proposal_md = save_proposal(repo.root, proposal)
    if proposal.provider == "ide":
        package = repo.system_dir / "proposals" / f"analysis-package-{record.source_hash[:12]}.json"
        atomic_write_text(package, json.dumps(request.to_dict(repo.root), ensure_ascii=False, indent=2) + "\n")
    atomic_write_text(_report_path(repo, record), json.dumps({"record": record.to_dict(repo.root), "proposal": proposal.to_dict()}, ensure_ascii=False, indent=2) + "\n")
    if dry_run:
        return ProcessingResult(str(record.source_file), "dry-run", "Vorschlag erzeugt; keine Änderung angewendet.", str(proposal_json), str(proposal_md))
    proposal_errors = validate_proposal(proposal)
    if proposal_errors:
        destination = _route(repo, record, proposal, "rejected")
        return ProcessingResult(str(record.source_file), "rejected", "Ungültiger Änderungsvorschlag: " + "; ".join(proposal_errors), str(proposal_json), str(proposal_md), str(destination))
    if proposal.processing_decision is ProcessingDecision.PENDING:
        _mark_hash(repo, record.source_hash)
        return ProcessingResult(str(record.source_file), "pending", "IDE-Analysepaket erzeugt; keine automatische Übernahme.", str(proposal_json), str(proposal_md))
    if proposal.processing_decision is ProcessingDecision.REJECT or proposal.risk_level is RiskLevel.HIGH:
        destination = _route(repo, record, proposal, "rejected" if proposal.processing_decision is ProcessingDecision.REJECT else "review")
        _mark_hash(repo, record.source_hash)
        return ProcessingResult(str(record.source_file), "review", "Hochrisiko-Eingabe wurde zur manuellen Prüfung verschoben.", str(proposal_json), str(proposal_md), str(destination))
    if proposal.risk_level.score > repo.config.auto_apply_max_risk.score:
        destination = _route(repo, record, proposal, "review")
        _mark_hash(repo, record.source_hash)
        return ProcessingResult(str(record.source_file), "review", "Risiko überschreitet die konfigurierte Auto-Apply-Grenze.", str(proposal_json), str(proposal_md), str(destination))
    try:
        manifest = load_manifest(repo.entity_dir(record.target_type.value, record.target_id), record.target_type)
        test_runner = (lambda: run_target_tests(manifest, repo.config.provider_timeout_seconds)) if repo.config.run_tests_after_update else None
        diff, _, _ = apply_proposal(repo, manifest, proposal, test_runner=test_runner)
        archive = _archive_source(repo, record, proposal, diff, "processed")
        _mark_hash(repo, record.source_hash)
        return ProcessingResult(str(record.source_file), "processed", "Änderung validiert und erfolgreich übernommen.", str(proposal_json), str(proposal_md), str(archive))
    except Exception as exc:
        LOGGER.exception("Anwendung fehlgeschlagen")
        destination = _route(repo, record, proposal, "review")
        _mark_hash(repo, record.source_hash)
        return ProcessingResult(str(record.source_file), "review", f"Änderung nicht übernommen; zur Prüfung verschoben: {exc}", str(proposal_json), str(proposal_md), str(destination))


def _mark_hash(repo: Repository, source_hash: str) -> None:
    store = HashStore(repo.system_dir / "state" / "processed-hashes.json")
    store.add(source_hash)
    store.save()


def process_all(repo: Repository, *, target_id: str | None = None, dry_run: bool = False) -> list[ProcessingResult]:
    from .scanner import scan_inboxes

    report = scan_inboxes(repo, target_id)
    results = [process_record(repo, record, dry_run=dry_run) for record in report.records]
    for issue in report.issues:
        if not dry_run and issue.target_type and issue.target_id and issue.path.exists() and "stabil" not in issue.reason:
            target = repo.entity_dir(issue.target_type.value, issue.target_id)
            destination_dir = target / "prompts" / "rejected" / issue.path.stem
            destination_dir.mkdir(parents=True, exist_ok=True)
            destination = destination_dir / issue.path.name
            move_within(issue.path, destination, repo.root)
            atomic_write_text(destination_dir / "report.md", f"# Ablehnung\n\n- Quelle: `{issue.path.name}`\n- Grund: {issue.reason}\n\nDer Inhalt wurde nicht analysiert oder protokolliert.\n")
            results.append(ProcessingResult(str(issue.path), "rejected", issue.reason, archive_path=str(destination)))
        else:
            results.append(ProcessingResult(str(issue.path), "issue", issue.reason))
    return results
