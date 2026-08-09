"""CLI für die skills-ref-Bibliothek."""

import json
import sys
from pathlib import Path

import click

from .errors import SkillError
from .parser import read_properties
from .prompt import to_prompt
from .validator import validate


def _is_skill_md_file(path: Path) -> bool:
    """Prüfen, ob der Pfad direkt auf eine SKILL.md- oder skill.md-Datei zeigt."""
    return path.is_file() and path.name.lower() == "skill.md"


@click.group()
@click.version_option()
def main():
    """Referenzbibliothek für Agent Skills."""
    pass


@main.command("validate")
@click.argument("skill_path", type=click.Path(exists=True, path_type=Path))
def validate_cmd(skill_path: Path):
    """Ein Skill-Verzeichnis validieren.

    Prüft, ob der Skill ein gültiges SKILL.md mit korrektem Frontmatter,
    passenden Namenskonventionen und erforderlichen Feldern besitzt.

    Exit-Codes:
        0: Gültiger Skill
        1: Validierungsfehler gefunden
    """
    if _is_skill_md_file(skill_path):
        skill_path = skill_path.parent

    errors = validate(skill_path)

    if errors:
        click.echo(f"Validation failed for {skill_path}:", err=True)
        for error in errors:
            click.echo(f"  - {error}", err=True)
        sys.exit(1)
    else:
        click.echo(f"Valid skill: {skill_path}")


@main.command("read-properties")
@click.argument("skill_path", type=click.Path(exists=True, path_type=Path))
def read_properties_cmd(skill_path: Path):
    """Skill-Eigenschaften lesen und als JSON ausgeben.

    Parst das YAML-Frontmatter aus SKILL.md und gibt die
    Eigenschaften als JSON aus.

    Exit-Codes:
        0: Erfolg
        1: Parse-Fehler
    """
    try:
        if _is_skill_md_file(skill_path):
            skill_path = skill_path.parent

        props = read_properties(skill_path)
        click.echo(json.dumps(props.to_dict(), indent=2))
    except SkillError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command("to-prompt")
@click.argument(
    "skill_paths", type=click.Path(exists=True, path_type=Path), nargs=-1, required=True
)
def to_prompt_cmd(skill_paths: tuple[Path, ...]):
    """<available_skills>-XML für Agent-Prompts erzeugen.

    Akzeptiert ein oder mehrere Skill-Verzeichnisse.

    Exit-Codes:
        0: Erfolg
        1: Fehler
    """
    try:
        resolved_paths = []
        for skill_path in skill_paths:
            if _is_skill_md_file(skill_path):
                resolved_paths.append(skill_path.parent)
            else:
                resolved_paths.append(skill_path)

        output = to_prompt(resolved_paths)
        click.echo(output)
    except SkillError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
