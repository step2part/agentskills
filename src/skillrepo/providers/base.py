"""Provider-Schnittstelle."""

from __future__ import annotations

from typing import Protocol

from ..models import AnalysisRequest, Proposal


class AnalyzerProvider(Protocol):
    name: str

    def analyze(self, request: AnalysisRequest) -> Proposal:
        """Erzeuge einen strukturierten Änderungsvorschlag."""


class ProviderError(RuntimeError):
    """Fehler bei einem Analyzer-Provider."""
