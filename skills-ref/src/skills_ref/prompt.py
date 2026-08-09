"""<available_skills>-XML-Prompt-Block für System-Prompts von Agenten erzeugen."""

import html
from pathlib import Path

from .parser import find_skill_md, read_properties


def to_prompt(skill_dirs: list[Path]) -> str:
    """Den <available_skills>-XML-Block zum Einfügen in Agent-Prompts erzeugen.

    Dieses XML-Format wird von Anthropic verwendet und für Claude-Modelle empfohlen.
    Skill-Clients können Skill-Informationen passend zu ihren Modellen
    oder Präferenzen anders formatieren.

    Args:
        skill_dirs: Liste der Pfade zu Skill-Verzeichnissen

    Returns:
        XML-Zeichenkette mit einem <available_skills>-Block, der für jeden
        Skill Name, Beschreibung und Speicherort enthält.

    Example output:
        <available_skills>
        <skill>
        <name>pdf-reader</name>
        <description>Read and extract text from PDF files</description>
        <location>/path/to/pdf-reader/SKILL.md</location>
        </skill>
        </available_skills>
    """
    if not skill_dirs:
        return "<available_skills>\n</available_skills>"

    lines = ["<available_skills>"]

    for skill_dir in skill_dirs:
        skill_dir = Path(skill_dir).resolve()
        props = read_properties(skill_dir)

        lines.append("<skill>")
        lines.append("<name>")
        lines.append(html.escape(props.name))
        lines.append("</name>")
        lines.append("<description>")
        lines.append(html.escape(props.description))
        lines.append("</description>")

        skill_md_path = find_skill_md(skill_dir)
        lines.append("<location>")
        lines.append(str(skill_md_path))
        lines.append("</location>")

        lines.append("</skill>")

    lines.append("</available_skills>")

    return "\n".join(lines)
