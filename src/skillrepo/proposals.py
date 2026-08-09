"""Speichern und Validieren strukturierter Änderungsvorschläge."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .models import Proposal
from .storage import atomic_write_json, atomic_write_text


def proposal_slug(source_file: str, source_hash: str) -> str:
    name = Path(source_file).stem.lower().replace(" ", "-")
    safe = "".join(char if char.isalnum() or char == "-" else "-" for char in name).strip("-")
    return f"{safe or 'prompt'}-{source_hash[:12]}"


def save_proposal(root: Path, proposal: Proposal) -> tuple[Path, Path]:
    directory = root / ".system" / "proposals"
    directory.mkdir(parents=True, exist_ok=True)
    slug = proposal_slug(proposal.source_file, proposal.source_hash)
    json_path = directory / f"{slug}.json"
    markdown_path = directory / f"{slug}.md"
    atomic_write_json(json_path, proposal.to_dict())
    atomic_write_text(markdown_path, render_proposal_markdown(proposal))
    return json_path, markdown_path


def render_proposal_markdown(proposal: Proposal) -> str:
    def bullets(values: list[str]) -> str:
        return "\n".join(f"- {value}" for value in values) or "- Keine"

    changes = "\n".join(
        f"- `{change.get('path', '')}` / `{change.get('section', '')}`: {change.get('action', 'append')}"
        for change in proposal.proposed_changes
    ) or "- Keine"
    return f"""# Änderungsvorschlag: {proposal.summary}

- Quelle: `{proposal.source_file}`
- SHA-256: `{proposal.source_hash}`
- Ziel: `{proposal.target_type.value}/{proposal.target_id}`
- Provider: `{proposal.provider}`
- Risiko: **{proposal.risk_level.value}**
- Entscheidung: **{proposal.processing_decision.value}**
- Empfohlene Versionserhöhung: `{proposal.recommended_version_bump}`
- Erstellt: `{proposal.created_at}`

## Zusammenfassung

{proposal.reasoning_summary}

## Klassifizierung

```json
{json.dumps(proposal.classification, ensure_ascii=False, indent=2)}
```

## Wiederverwendbare Erkenntnisse

{bullets(proposal.reusable_findings)}

## Projektspezifische Erkenntnisse

{bullets(proposal.project_specific_findings)}

## Duplikate

{bullets(proposal.duplicates)}

## Konflikte

{bullets(proposal.conflicts)}

## Betroffene Dateien und Abschnitte

{bullets(proposal.affected_files)}

{bullets(proposal.affected_sections)}

## Vorgeschlagene Änderungen

{changes}

## Vorgeschlagene Tests

{bullets(proposal.proposed_tests)}
"""


def validate_proposal(proposal: Proposal) -> list[str]:
    errors: list[str] = []
    if len(proposal.source_hash) != 64 or any(c not in "0123456789abcdef" for c in proposal.source_hash.lower()):
        errors.append("source_hash ist kein SHA-256-Hash")
    if not proposal.target_id:
        errors.append("target_id darf nicht leer sein")
    for change in proposal.proposed_changes:
        path = Path(str(change.get("path", "")))
        if path.is_absolute() or ".." in path.parts:
            errors.append(f"Unsicherer Änderungspfad: {path}")
        if change.get("action", "append") not in {"append", "replace"}:
            errors.append(f"Unbekannte Änderungsaktion: {change.get('action')}")
        if not change.get("section"):
            errors.append("Jede Änderung benötigt einen Abschnitt")
    return errors
