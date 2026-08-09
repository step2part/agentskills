"""Ausnahmen im Zusammenhang mit Skills."""


class SkillError(Exception):
    """Basisausnahme für alle skillbezogenen Fehler."""

    pass


class ParseError(SkillError):
    """Wird ausgelöst, wenn das Parsen von SKILL.md fehlschlägt."""

    pass


class ValidationError(SkillError):
    """Wird ausgelöst, wenn Skill-Eigenschaften ungültig sind.

    Attributes:
        errors: Liste der Validierungsfehlermeldungen (kann nur einen Eintrag enthalten)
    """

    def __init__(self, message: str, errors: list[str] | None = None):
        super().__init__(message)
        self.errors = errors if errors is not None else [message]
