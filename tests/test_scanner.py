from pathlib import Path

from skillrepo.scanner import parse_prompt_frontmatter, scan_inboxes

from .conftest import make_skill


def test_inbox_detection(repo):
    target = make_skill(repo)
    source = target / "prompts" / "inbox" / "2026-08-09-erkenntnis.md"
    source.write_text("# Neue Erkenntnis\n\nMehr Qualität.", encoding="utf-8")
    report = scan_inboxes(repo)
    assert len(report.records) == 1
    assert report.records[0].target_id == "test-skill"


def test_frontmatter_parsing():
    metadata, content = parse_prompt_frontmatter("---\ntitle: Test\nchange_type: example\n---\n\nInhalt")
    assert metadata["title"] == "Test"
    assert content == "Inhalt"


def test_file_without_frontmatter(repo):
    target = make_skill(repo)
    (target / "prompts" / "inbox" / "plain.txt").write_text("Ohne Frontmatter", encoding="utf-8")
    report = scan_inboxes(repo)
    assert report.records[0].metadata == {}


def test_sha256_duplicate_detection(repo):
    target = make_skill(repo)
    source = target / "prompts" / "inbox" / "one.md"
    source.write_text("Gleicher Inhalt", encoding="utf-8")
    from skillrepo.analyzer import process_all
    process_all(repo, dry_run=False)
    second = target / "prompts" / "inbox" / "two.md"
    second.write_text("Gleicher Inhalt", encoding="utf-8")
    assert scan_inboxes(repo).records[0].duplicate is True


def test_unsupported_extension(repo):
    target = make_skill(repo)
    (target / "prompts" / "inbox" / "data.json").write_text("{}", encoding="utf-8")
    report = scan_inboxes(repo)
    assert any("Nicht unterstützte" in issue.reason for issue in report.issues)


def test_file_too_large(repo):
    target = make_skill(repo)
    (target / "prompts" / "inbox" / "large.md").write_text("x" * 20, encoding="utf-8")
    repo.config.max_file_size_bytes = 10
    assert any("Maximalgröße" in issue.reason for issue in scan_inboxes(repo).issues)


def test_path_with_spaces(repo):
    target = make_skill(repo)
    source = target / "prompts" / "inbox" / "with spaces.md"
    source.write_text("Pfad mit Leerzeichen", encoding="utf-8")
    assert scan_inboxes(repo).records[0].source_file.name == "with spaces.md"


def test_interrupted_write_is_reported(repo, monkeypatch):
    target = make_skill(repo)
    (target / "prompts" / "inbox" / "partial.md").write_text("Teil", encoding="utf-8")
    monkeypatch.setattr("skillrepo.scanner.is_stable", lambda path, delay=0.05: False)
    assert any("stabil" in issue.reason for issue in scan_inboxes(repo).issues)


def test_secret_like_input_is_rejected(repo):
    target = make_skill(repo)
    (target / "prompts" / "inbox" / "secret.md").write_text("password: geheim", encoding="utf-8")
    assert any("Zugangsdaten" in issue.reason for issue in scan_inboxes(repo).issues)
