from pathlib import Path

from click.testing import CliRunner

from skillrepo.catalog import build_catalog, write_catalog
from skillrepo.cli import main
from skillrepo.renderer import render_entity
from skillrepo.validator import validate_repository

from .conftest import make_agent, make_repo, make_skill


def test_catalog_update(repo):
    make_skill(repo)
    write_catalog(repo)
    assert "test-skill" in (repo.root / "catalog.yaml").read_text(encoding="utf-8")
    assert "test-skill" in (repo.root / "CATALOG.md").read_text(encoding="utf-8")


def test_render_skill(repo):
    make_skill(repo)
    rendered = render_entity(repo, "skill", "test-skill")
    assert "Konsolidierter skill" in rendered
    assert "## Zweck" in rendered


def test_render_agent_with_multiple_skills(repo):
    first = make_skill(repo, "first-skill")
    second = make_skill(repo, "second-skill")
    make_agent(repo, skills=[first.name, second.name])
    rendered = render_entity(repo, "agent", "test-agent")
    assert "Referenzierter Skill: first-skill" in rendered
    assert "Referenzierter Skill: second-skill" in rendered


def test_missing_agent_skill_is_validation_error(repo):
    make_agent(repo, skills=["missing"])
    assert any("unbekannte Abhängigkeit" in error for error in validate_repository(repo))


def test_cli_init_new_and_json(tmp_path):
    root = tmp_path / "repo"
    source_templates = Path(__file__).parents[1] / "templates"
    import shutil
    shutil.copytree(source_templates, root / "templates")
    runner = CliRunner()
    result = runner.invoke(main, ["--root", str(root), "init"])
    assert result.exit_code == 0, result.output
    result = runner.invoke(main, ["--root", str(root), "new", "skill", "cli-skill"])
    assert result.exit_code == 0, result.output
    result = runner.invoke(main, ["--root", str(root), "list", "--json"])
    assert result.exit_code == 0, result.output
    assert "cli-skill" in result.output


def test_cli_status_json(repo):
    make_skill(repo)
    runner = CliRunner()
    result = runner.invoke(main, ["--root", str(repo.root), "status", "--json"])
    assert result.exit_code == 0, result.output
    assert '"skills": 1' in result.output


def test_feedback_copies_file_without_deleting(repo, tmp_path):
    make_skill(repo)
    source = tmp_path / "erkenntnis mit leerzeichen.md"
    source.write_text("Neue Erkenntnis", encoding="utf-8")
    runner = CliRunner()
    result = runner.invoke(main, ["--root", str(repo.root), "feedback", "skill", "test-skill", "--file", str(source), "--source-project", "Projekt X"])
    assert result.exit_code == 0, result.output
    assert source.exists()
    assert list((repo.skills_dir / "test-skill" / "prompts" / "inbox").glob("*.md"))
