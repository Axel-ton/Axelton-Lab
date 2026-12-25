"""Evaluate whether a reusable method may be proposed in a new domain."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from uuid import uuid4


class MethodValidation(StrEnum):
    UNVALIDATED = "unvalidated"
    REVIEWED = "reviewed"
    CORROBORATED = "corroborated"
    VERIFIED = "verified"
    REJECTED = "rejected"


class TransferStatus(StrEnum):
    INSUFFICIENT_MATCH = "insufficient_match"
    NEEDS_CONTEXT = "needs_context"
    PROVISIONAL = "provisional"
    REJECTED = "rejected"


@dataclass(frozen=True)
class ReusableMethod:
    title: str
    source_project: str
    concept_ids: tuple[str, ...]
    steps: tuple[str, ...]
    required_context: tuple[str, ...] = ()
    evidence_refs: tuple[str, ...] = ()
    validation: MethodValidation = MethodValidation.UNVALIDATED
    verified_successes: int = 0
    method_id: str = field(default_factory=lambda: str(uuid4()))

    def __post_init__(self) -> None:
        if not self.title.strip() or not self.source_project.strip():
            raise ValueError("Reusable methods require a title and source project.")
        if not self.concept_ids or not self.steps:
            raise ValueError("Reusable methods require concepts and at least one method step.")
        if self.verified_successes < 0:
            raise ValueError("verified_successes cannot be negative.")
        if self.validation == MethodValidation.VERIFIED and not self.evidence_refs:
            raise ValueError("Verified methods require evidence references.")


@dataclass(frozen=True)
class TransferAssessment:
    method_id: str
    status: TransferStatus
    matched_concepts: tuple[str, ...]
    missing_concepts: tuple[str, ...]
    not_checked_concepts: tuple[str, ...]
    missing_context: tuple[str, ...]
    confidence_score: float
    confidence_is_heuristic: bool
    retrieval_eligible: bool
    can_propose: bool
    execution_authorized: bool = False


_EVIDENCE_WEIGHT = {
    MethodValidation.UNVALIDATED: 0.20,
    MethodValidation.REVIEWED: 0.45,
    MethodValidation.CORROBORATED: 0.70,
    MethodValidation.VERIFIED: 0.90,
    MethodValidation.REJECTED: 0.0,
}


def evaluate_method_transfer(
    method: ReusableMethod,
    *,
    mission_concepts: set[str],
    known_context: Mapping[str, str],
    unassessed_concepts: set[str] | None = None,
    minimum_matches: int = 2,
) -> TransferAssessment:
    """Score fit heuristically; confidence informs review but never grants authority."""
    required = tuple(dict.fromkeys(method.concept_ids))
    threshold = min(max(minimum_matches, 1), len(required))
    unassessed = unassessed_concepts or set()
    matched = tuple(item for item in required if item in mission_concepts)
    not_checked = tuple(item for item in required if item in unassessed and item not in matched)
    missing_concepts = tuple(
        item for item in required
        if item not in mission_concepts and item not in unassessed
    )
    missing_context = tuple(
        key for key in method.required_context
        if not str(known_context.get(key, "")).strip()
    )

    concept_coverage = len(matched) / len(required)
    context_coverage = (
        1.0 if not method.required_context
        else (len(method.required_context) - len(missing_context)) / len(method.required_context)
    )
    evidence_quality = _EVIDENCE_WEIGHT[method.validation]
    experience = min(method.verified_successes / 5.0, 1.0)
    score = round(
        0.35 * concept_coverage
        + 0.35 * evidence_quality
        + 0.20 * context_coverage
        + 0.10 * experience,
        3,
    )

    retrieval_eligible = (
        len(matched) >= threshold and method.validation != MethodValidation.REJECTED
    )
    if method.validation == MethodValidation.REJECTED:
        status = TransferStatus.REJECTED
    elif not retrieval_eligible:
        status = TransferStatus.INSUFFICIENT_MATCH
    elif missing_context:
        status = TransferStatus.NEEDS_CONTEXT
    else:
        status = TransferStatus.PROVISIONAL

    return TransferAssessment(
        method_id=method.method_id,
        status=status,
        matched_concepts=matched,
        missing_concepts=missing_concepts,
        not_checked_concepts=not_checked,
        missing_context=missing_context,
        confidence_score=score,
        confidence_is_heuristic=True,
        retrieval_eligible=retrieval_eligible,
        can_propose=retrieval_eligible,
        execution_authorized=False,
    )
