from pathlib import Path

from skillrepo.models import EntityType
from skillrepo.validator import load_manifest, validate_entity, validate_id, validate_repository

from .conftest import make_agent, make_repo, make_skill


def test_valid_skill(repo):
    target = make_skill(repo)
    assert validate_entity(target, EntityType.SKILL) == []


def test_valid_agent(repo):
    skill = make_skill(repo)
    agent = make_agent(repo, skills=[skill.name])
    assert validate_entity(agent, EntityType.AGENT) == []


def test_invalid_id():
    assert not validate_id("Bad_ID")
    assert not validate_id("bad--id")
    assert validate_id("good-id-2")


def test_folder_name_mismatch(repo):
    target = make_skill(repo, "folder-name")
    data = (target / "skill.yaml").read_text(encoding="utf-8").replace("id: folder-name", "id: other-name")
    (target / "skill.yaml").write_text(data, encoding="utf-8")
    assert any("Ordnername" in error for error in validate_entity(target, EntityType.SKILL))


def test_missing_manifest(repo):
    target = repo.skills_dir / "missing-manifest"
    target.mkdir()
    assert any("Manifest fehlt" in error for error in validate_entity(target, EntityType.SKILL))


def test_missing_entrypoint(repo):
    target = make_skill(repo)
    (target / "SKILL.md").unlink()
    assert any("Einstiegspunkt fehlt" in error for error in validate_entity(target, EntityType.SKILL))


def test_unknown_dependency(repo):
    make_skill(repo, dependencies=["missing-skill"])
    assert any("unbekannte Abhängigkeit" in error for error in validate_repository(repo))


def test_cyclic_dependency(repo):
    make_skill(repo, "skill-a", dependencies=["skill-b"])
    make_skill(repo, "skill-b", dependencies=["skill-a"])
    assert any("Zyklische Abhängigkeit" in error for error in validate_repository(repo))


def test_broken_yaml(repo):
    target = make_skill(repo)
    (target / "skill.yaml").write_text("id: [broken", encoding="utf-8")
    assert any("Fehlerhaftes YAML" in error for error in validate_entity(target, EntityType.SKILL))


def test_manifest_roundtrip(repo):
    target = make_skill(repo)
    manifest = load_manifest(target)
    assert manifest.id == "test-skill"
    assert manifest.version == "0.1.0"
