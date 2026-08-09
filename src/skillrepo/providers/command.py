"""Sicherer Provider für einen konfigurierten Headless-Befehl."""

from __future__ import annotations

import json
import shlex
import subprocess

from ..models import AnalysisRequest, Proposal
from .base import ProviderError


class CommandProvider:
    name = "command"

    def __init__(self, command: str | list[str], timeout_seconds: int = 300):
        self.command = shlex.split(command, posix=True) if isinstance(command, str) else list(command)
        self.timeout_seconds = timeout_seconds
        if not self.command:
            raise ProviderError("Der Command-Provider benötigt einen nicht-leeren Befehl")

    def analyze(self, request: AnalysisRequest) -> Proposal:
        payload = json.dumps(request.to_dict(), ensure_ascii=False)
        try:
            completed = subprocess.run(
                self.command, input=payload, text=True, capture_output=True,
                timeout=self.timeout_seconds, shell=False, check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise ProviderError(f"Command-Provider Timeout nach {self.timeout_seconds} Sekunden") from exc
        except OSError as exc:
            raise ProviderError(f"Command-Provider konnte nicht gestartet werden: {exc}") from exc
        if completed.returncode != 0:
            raise ProviderError(f"Command-Provider beendet mit Exit-Code {completed.returncode}: {completed.stderr[-500:]}")
        try:
            data = json.loads(completed.stdout)
            proposal = Proposal.from_dict(data)
        except (json.JSONDecodeError, TypeError, ValueError) as exc:
            raise ProviderError(f"Command-Provider lieferte kein gültiges Proposal-JSON: {exc}") from exc
        proposal.provider = self.name
        return proposal
