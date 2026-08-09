"""Datenmodelle für Agent Skills."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SkillProperties:
    """Aus dem Frontmatter einer SKILL.md gelesene Skill-Eigenschaften.

    Attributes:
        name: Skill-Name in kebab-case (erforderlich)
        description: Was der Skill tut und wann das Modell ihn verwenden soll (erforderlich)
        license: Lizenz des Skills (optional)
        compatibility: Kompatibilitätsinformationen für den Skill (optional)
        allowed_tools: Vom Skill benötigte Werkzeugmuster (optional, experimentell)
        metadata: Schlüssel-Wert-Paare für clientspezifische Eigenschaften (standardmäßig
            leeres Wörterbuch; wird bei leerem Inhalt aus der to_dict()-Ausgabe ausgelassen)
    """

    name: str
    description: str
    license: Optional[str] = None
    compatibility: Optional[str] = None
    allowed_tools: Optional[str] = None
    metadata: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict:
        """In ein Wörterbuch umwandeln und None-Werte auslassen."""
        result = {"name": self.name, "description": self.description}
        if self.license is not None:
            result["license"] = self.license
        if self.compatibility is not None:
            result["compatibility"] = self.compatibility
        if self.allowed_tools is not None:
            result["allowed-tools"] = self.allowed_tools
        if self.metadata:
            result["metadata"] = self.metadata
        return result
