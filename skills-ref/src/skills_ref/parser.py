"""Parsen des YAML-Frontmatters von SKILL.md-Dateien."""

from pathlib import Path
from typing import Optional

import strictyaml

from .errors import ParseError, ValidationError
from .models import SkillProperties


def find_skill_md(skill_dir: Path) -> Optional[Path]:
    """Die SKILL.md-Datei in einem Skill-Verzeichnis finden.

    SKILL.md (Großschreibung) wird bevorzugt, skill.md (Kleinschreibung) aber akzeptiert.

    Args:
        skill_dir: Pfad zum Skill-Verzeichnis

    Returns:
        Pfad zur SKILL.md-Datei oder None, wenn sie nicht gefunden wurde
    """
    for name in ("SKILL.md", "skill.md"):
        path = skill_dir / name
        if path.exists():
            return path
    return None


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """YAML-Frontmatter aus dem Inhalt von SKILL.md parsen.

    Args:
        content: Roher Inhalt der SKILL.md-Datei

    Returns:
        Tupel aus (Metadaten-Wörterbuch, Markdown-Hauptteil)

    Raises:
        ParseError: Wenn Frontmatter fehlt oder ungültig ist
    """
    if not content.startswith("---"):
        raise ParseError("SKILL.md must start with YAML frontmatter (---)")

    parts = content.split("---", 2)
    if len(parts) < 3:
        raise ParseError("SKILL.md frontmatter not properly closed with ---")

    frontmatter_str = parts[1]
    body = parts[2].strip()

    try:
        parsed = strictyaml.load(frontmatter_str)
        metadata = parsed.data
    except strictyaml.YAMLError as e:
        raise ParseError(f"Invalid YAML in frontmatter: {e}")

    if not isinstance(metadata, dict):
        raise ParseError("SKILL.md frontmatter must be a YAML mapping")

    if "metadata" in metadata and isinstance(metadata["metadata"], dict):
        metadata["metadata"] = {str(k): str(v) for k, v in metadata["metadata"].items()}

    return metadata, body


def read_properties(skill_dir: Path) -> SkillProperties:
    """Skill-Eigenschaften aus dem Frontmatter von SKILL.md lesen.

    Diese Funktion parst das Frontmatter und gibt die Eigenschaften zurück.
    Sie führt KEINE vollständige Validierung durch. Verwende dafür validate().

    Args:
        skill_dir: Pfad zum Skill-Verzeichnis

    Returns:
        SkillProperties mit den gelesenen Metadaten

    Raises:
        ParseError: Wenn SKILL.md fehlt oder ungültiges YAML enthält
        ValidationError: Wenn erforderliche Felder (name, description) fehlen
    """
    skill_dir = Path(skill_dir)
    skill_md = find_skill_md(skill_dir)

    if skill_md is None:
        raise ParseError(f"SKILL.md not found in {skill_dir}")

    content = skill_md.read_text()
    metadata, _ = parse_frontmatter(content)

    if "name" not in metadata:
        raise ValidationError("Missing required field in frontmatter: name")
    if "description" not in metadata:
        raise ValidationError("Missing required field in frontmatter: description")

    name = metadata["name"]
    description = metadata["description"]

    if not isinstance(name, str) or not name.strip():
        raise ValidationError("Field 'name' must be a non-empty string")
    if not isinstance(description, str) or not description.strip():
        raise ValidationError("Field 'description' must be a non-empty string")

    return SkillProperties(
        name=name.strip(),
        description=description.strip(),
        license=metadata.get("license"),
        compatibility=metadata.get("compatibility"),
        allowed_tools=metadata.get("allowed-tools"),
        metadata=metadata.get("metadata"),
    )
