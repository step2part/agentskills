"""Zentrale, serialisierbare Datenmodelle der Repository-Engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any


class EntityType(StrEnum):
    SKILL = "skill"
    AGENT = "agent"


class EntityStatus(StrEnum):
    DRAFT = "draft"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def score(self) -> int:
        return {RiskLevel.LOW: 0, RiskLevel.MEDIUM: 1, RiskLevel.HIGH: 2}[self]


class ProcessingDecision(StrEnum):
    AUTO_APPLY = "auto_apply"
    REVIEW = "review"
    REJECT = "reject"
    PENDING = "pending"
    DUPLICATE = "duplicate"


@dataclass(slots=True)
class Manifest:
    id: str
    name: str
    type: EntityType
    version: str
    status: EntityStatus
    summary: str
    tags: list[str]
    entrypoint: str
    dependencies: list[str]
    created_at: str
    updated_at: str
    path: Path
    skills: list[str] = field(default_factory=list)
    tools: list[str] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict, repr=False)

    def to_dict(self, relative_path: str | None = None) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": self.id,
            "name": self.name,
            "type": self.type.value,
            "version": self.version,
            "status": self.status.value,
            "summary": self.summary,
            "tags": self.tags,
            "entrypoint": self.entrypoint,
            "dependencies": self.dependencies,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
        if self.type is EntityType.AGENT:
            data.update({"skills": self.skills, "tools": self.tools, "permissions": self.permissions})
        if relative_path is not None:
            data["path"] = relative_path
        return data


@dataclass(slots=True)
class PromptRecord:
    source_file: Path
    target_type: EntityType
    target_id: str
    source_hash: str
    timestamp: str
    size_bytes: int
    file_type: str
    metadata: dict[str, Any]
    content: str
    duplicate: bool = False

    def to_dict(self, root: Path | None = None) -> dict[str, Any]:
        source = str(self.source_file)
        if root is not None:
            try:
                source = self.source_file.resolve().relative_to(root.resolve()).as_posix()
            except ValueError:
                pass
        return {
            "source_file": source,
            "target_type": self.target_type.value,
            "target_id": self.target_id,
            "source_hash": self.source_hash,
            "timestamp": self.timestamp,
            "size_bytes": self.size_bytes,
            "file_type": self.file_type,
            "metadata": self.metadata,
            "duplicate": self.duplicate,
        }


@dataclass(slots=True)
class AnalysisRequest:
    record: PromptRecord
    manifest: Manifest
    target_content: str
    changelog: str
    prompt_library: list[str]
    knowledge: list[str]
    examples: list[str]
    tests: list[str]
    referenced_skills: list[str] = field(default_factory=list)

    def to_dict(self, root: Path | None = None) -> dict[str, Any]:
        return {
            "record": self.record.to_dict(root),
            "manifest": self.manifest.to_dict(),
            "target_content": self.target_content,
            "changelog": self.changelog,
            "prompt_library": self.prompt_library,
            "knowledge": self.knowledge,
            "examples": self.examples,
            "tests": self.tests,
            "referenced_skills": self.referenced_skills,
        }


@dataclass(slots=True)
class Proposal:
    source_file: str
    source_hash: str
    target_type: EntityType
    target_id: str
    summary: str
    classification: dict[str, Any]
    reusable_findings: list[str]
    project_specific_findings: list[str]
    duplicates: list[str]
    conflicts: list[str]
    affected_files: list[str]
    affected_sections: list[str]
    proposed_changes: list[dict[str, Any]]
    proposed_tests: list[str]
    risk_level: RiskLevel
    recommended_version_bump: str
    processing_decision: ProcessingDecision
    reasoning_summary: str
    created_at: str
    provider: str = "unknown"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["target_type"] = self.target_type.value
        data["risk_level"] = self.risk_level.value
        data["processing_decision"] = self.processing_decision.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Proposal":
        required = {
            "source_file", "source_hash", "target_type", "target_id", "summary",
            "classification", "reusable_findings", "project_specific_findings", "duplicates",
            "conflicts", "affected_files", "affected_sections", "proposed_changes",
            "proposed_tests", "risk_level", "recommended_version_bump", "processing_decision",
            "reasoning_summary", "created_at",
        }
        missing = sorted(required - set(data))
        if missing:
            raise ValueError(f"Proposal enthält erforderliche Felder nicht: {', '.join(missing)}")
        return cls(
            source_file=str(data["source_file"]),
            source_hash=str(data["source_hash"]),
            target_type=EntityType(data["target_type"]),
            target_id=str(data["target_id"]),
            summary=str(data["summary"]),
            classification=dict(data["classification"] or {}),
            reusable_findings=list(data["reusable_findings"] or []),
            project_specific_findings=list(data["project_specific_findings"] or []),
            duplicates=list(data["duplicates"] or []),
            conflicts=list(data["conflicts"] or []),
            affected_files=list(data["affected_files"] or []),
            affected_sections=list(data["affected_sections"] or []),
            proposed_changes=list(data["proposed_changes"] or []),
            proposed_tests=list(data["proposed_tests"] or []),
            risk_level=RiskLevel(data["risk_level"]),
            recommended_version_bump=str(data["recommended_version_bump"]),
            processing_decision=ProcessingDecision(data["processing_decision"]),
            reasoning_summary=str(data["reasoning_summary"]),
            created_at=str(data["created_at"]),
            provider=str(data.get("provider", "unknown")),
        )


@dataclass(slots=True)
class ScanIssue:
    path: Path
    reason: str
    target_type: EntityType | None = None
    target_id: str | None = None


@dataclass(slots=True)
class ScanReport:
    records: list[PromptRecord] = field(default_factory=list)
    issues: list[ScanIssue] = field(default_factory=list)


@dataclass(slots=True)
class ProcessingResult:
    source_file: str
    decision: str
    message: str
    proposal_json: str | None = None
    proposal_markdown: str | None = None
    archive_path: str | None = None
