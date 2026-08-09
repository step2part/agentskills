from pathlib import Path

import pytest

from skillrepo.analyzer import process_all
from skillrepo.proposals import validate_proposal
from skillrepo.models import Proposal, EntityType, ProcessingDecision, RiskLevel
from skillrepo.updater import bump_version

from .conftest import make_skill


def add_prompt(repo, text: str, name: str = "input.md") -> Path:
    target = repo.skills_dir / "test-skill" / "prompts" / "inbox"
    path = target / name
    path.write_text(text, encoding="utf-8")
    return path


def test_low_risk_auto_apply(repo):
    make_skill(repo)
    add_prompt(repo, "# Beispiel\n\nErgänze ein Beispiel.")
    result = process_all(repo)[0]
    target = repo.skills_dir / "test-skill"
    assert result.decision == "processed"
    assert "Ergänze ein Beispiel" in (target / "SKILL.md").read_text(encoding="utf-8")
    assert "0.1.1" in (target / "skill.yaml").read_text(encoding="utf-8")
    assert list((target / "prompts" / "processed").iterdir())
    archive = next((target / "prompts" / "processed").iterdir())
    assert (archive / "report.md").exists()
    assert (target / "CHANGELOG.md").read_text(encoding="utf-8").count("0.1.1") == 1


def test_same_prompt_is_not_processed_twice(repo):
    make_skill(repo)
    add_prompt(repo, "Beispiel einmal")
    assert process_all(repo)[0].decision == "processed"
    add_prompt(repo, "Beispiel einmal", "again.md")
    assert process_all(repo)[0].decision == "duplicate"


def test_medium_risk_goes_to_review(repo):
    make_skill(repo)
    add_prompt(repo, "Neue Entscheidungsregel für ein Tool")
    result = process_all(repo)[0]
    assert result.decision == "review"
    assert list((repo.skills_dir / "test-skill" / "prompts" / "review").iterdir())


def test_high_risk_goes_to_review(repo):
    make_skill(repo)
    add_prompt(repo, "Löschen und Berechtigungen erweitern")
    assert process_all(repo)[0].decision == "review"


def test_dry_run_does_not_change_target(repo):
    make_skill(repo)
    add_prompt(repo, "Beispiel Änderung")
    before = (repo.skills_dir / "test-skill" / "SKILL.md").read_text(encoding="utf-8")
    result = process_all(repo, dry_run=True)[0]
    assert result.decision == "dry-run"
    assert before == (repo.skills_dir / "test-skill" / "SKILL.md").read_text(encoding="utf-8")


def test_invalid_proposal():
    proposal = Proposal(
        source_file="x.md", source_hash="bad", target_type=EntityType.SKILL, target_id="x", summary="x",
        classification={}, reusable_findings=[], project_specific_findings=[], duplicates=[], conflicts=[], affected_files=[], affected_sections=[],
        proposed_changes=[{"path": "../secret.txt", "section": "## X", "content": "x"}], proposed_tests=[], risk_level=RiskLevel.LOW,
        recommended_version_bump="patch", processing_decision=ProcessingDecision.AUTO_APPLY, reasoning_summary="x", created_at="now",
    )
    errors = validate_proposal(proposal)
    assert any("SHA-256" in error for error in errors)
    assert any("Unsicherer" in error for error in errors)


def test_version_bumps():
    assert bump_version("1.2.3", "patch") == "1.2.4"
    assert bump_version("1.2.3", "minor") == "1.3.0"
    assert bump_version("1.2.3", "major") == "2.0.0"


def test_rollback_on_validation_error(repo, monkeypatch):
    make_skill(repo)
    add_prompt(repo, "Beispiel Änderung")
    original = (repo.skills_dir / "test-skill" / "SKILL.md").read_text(encoding="utf-8")
    monkeypatch.setattr("skillrepo.updater.validate_entity", lambda *args: ["simulierter Fehler"])
    result = process_all(repo)[0]
    assert result.decision == "review"
    assert (repo.skills_dir / "test-skill" / "SKILL.md").read_text(encoding="utf-8") == original


def test_target_tests_failure_rolls_back(repo):
    target = make_skill(repo)
    (target / "tests" / "test_failure.py").write_text("def test_failure():\n    assert False\n", encoding="utf-8")
    add_prompt(repo, "Beispiel Änderung")
    original = (target / "SKILL.md").read_text(encoding="utf-8")
    result = process_all(repo)[0]
    assert result.decision == "review"
    assert (target / "SKILL.md").read_text(encoding="utf-8") == original


def test_conflict_is_review(repo):
    make_skill(repo)
    add_prompt(repo, "Widerspruch zur bestehenden Regel")
    assert process_all(repo)[0].decision == "review"


def test_unsupported_file_moves_to_rejected_on_process(repo):
    target = make_skill(repo)
    source = target / "prompts" / "inbox" / "bad.json"
    source.write_text("{}", encoding="utf-8")
    result = process_all(repo)[0]
    assert result.decision == "rejected"
    assert not source.exists()
