"""Provider, der ein Analysepaket für die IDE-KI vorbereitet."""

from __future__ import annotations

from datetime import datetime, timezone

from ..models import AnalysisRequest, ProcessingDecision, Proposal, RiskLevel


class IdeProvider:
    name = "ide"

    def analyze(self, request: AnalysisRequest) -> Proposal:
        return Proposal(
            source_file=str(request.record.source_file), source_hash=request.record.source_hash,
            target_type=request.record.target_type, target_id=request.record.target_id,
            summary="Analysepaket für die IDE-KI vorbereitet", classification={"mode": "ide", "requires_human_agent": True},
            reusable_findings=[], project_specific_findings=[], duplicates=[], conflicts=[],
            affected_files=[request.manifest.entrypoint], affected_sections=[], proposed_changes=[],
            proposed_tests=["Die IDE-KI muss einen vollständigen Proposal-JSON-Vorschlag erzeugen."],
            risk_level=RiskLevel.MEDIUM, recommended_version_bump="patch", processing_decision=ProcessingDecision.PENDING,
            reasoning_summary="Kein semantischer KI-Aufruf wurde ausgeführt. Die IDE-KI kann das Analysepaket unter .system/proposals ergänzen und anschließend validieren lassen.",
            created_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"), provider=self.name,
        )
