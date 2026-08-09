"""Deterministischer Provider für lokale Tests und einen sicheren Demo-Modus."""

from __future__ import annotations

from datetime import datetime, timezone

from ..models import AnalysisRequest, ProcessingDecision, Proposal, RiskLevel


class MockProvider:
    name = "mock"

    def analyze(self, request: AnalysisRequest) -> Proposal:
        text = request.record.content.strip()
        lowered = text.lower()
        risk = RiskLevel.LOW
        bump = "patch"
        if any(word in lowered for word in ("löschen", "loeschen", "überschreiben", "ueberschreiben", "secret", "passwort", "berechtigung")):
            risk, bump = RiskLevel.HIGH, "major"
        elif any(word in lowered for word in ("tool", "workflow", "entscheidungsregel", "entscheidung", "abhängigkeit", "abhaengigkeit")):
            risk, bump = RiskLevel.MEDIUM, "minor"
        summary = next((line.lstrip("#- ").strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")), "Neue Erkenntnis")[:160]
        section = "Beispiele" if any(word in lowered for word in ("beispiel", "example")) else "Qualitätskriterien"
        if "fehler" in lowered or "exception" in lowered:
            section = "Fehlerbehandlung"
        content = f"- {summary}"
        duplicates = ["Die vorgeschlagene Erkenntnis ist bereits im Zieltext enthalten."] if summary.lower() in request.target_content.lower() else []
        conflicts = ["Die Quelle nennt ausdrücklich einen Konflikt oder Widerspruch."] if any(word in lowered for word in ("konflikt", "widerspruch", "widerspricht")) else []
        if duplicates or conflicts:
            risk, decision = RiskLevel.MEDIUM, ProcessingDecision.REVIEW
        else:
            decision = ProcessingDecision.AUTO_APPLY if risk is RiskLevel.LOW else ProcessingDecision.REVIEW
        classification = {
            "change_type": request.record.metadata.get("change_type", "unknown"),
            "generalizable": risk is not RiskLevel.HIGH,
            "source_project": request.record.metadata.get("source_project"),
        }
        return Proposal(
            source_file=str(request.record.source_file), source_hash=request.record.source_hash,
            target_type=request.record.target_type, target_id=request.record.target_id, summary=summary,
            classification=classification, reusable_findings=[summary] if risk is not RiskLevel.HIGH else [],
            project_specific_findings=[str(request.record.metadata["source_project"])] if request.record.metadata.get("source_project") else [],
            duplicates=duplicates, conflicts=conflicts, affected_files=[request.manifest.entrypoint], affected_sections=[f"## {section}"],
            proposed_changes=[{"path": request.manifest.entrypoint, "section": f"## {section}", "action": "append", "content": content}] if risk is not RiskLevel.HIGH else [],
            proposed_tests=[f"Prüfe den Abschnitt ## {section} und die Manifestvalidierung."], risk_level=risk,
            recommended_version_bump=bump, processing_decision=decision,
            reasoning_summary="Der Mock-Provider erzeugt deterministisch einen begrenzten, abschnittsweisen Vorschlag. Hochriskante Inhalte werden nicht übernommen.",
            created_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"), provider=self.name,
        )
