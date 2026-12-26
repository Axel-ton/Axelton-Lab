"""Non-destructive, evidence-driven analysis of incomplete project deliverables.

This module compares a declared deliverable manifest with an observed inventory.
It creates a reconstruction plan only; it never writes files, executes code, or
claims that missing historical content can be recreated without evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import PurePosixPath
import re
from typing import Iterable


class GapStatus(str, Enum):
    PRESENT = "present"
    RECOVERABLE = "recoverable"
    RECONSTRUCTABLE = "reconstructable"
    UNRESOLVED = "unresolved"
    OPTIONAL_MISSING = "optional_missing"


class GapAction(str, Enum):
    NONE = "none"
    RECOVER_FROM_SOURCE = "recover_from_source"
    RECONSTRUCT_FROM_SPECIFICATION = "reconstruct_from_specification"
    REQUEST_EVIDENCE_OR_INPUT = "request_evidence_or_input"
    REVIEW_OPTIONAL = "review_optional"


@dataclass(frozen=True)
class ArtifactRequirement:
    """A declared deliverable and the evidence available to rebuild it."""

    path: str
    required: bool = True
    recovery_refs: tuple[str, ...] = ()
    specification_refs: tuple[str, ...] = ()
    depends_on: tuple[str, ...] = ()


@dataclass(frozen=True)
class GapItem:
    path: str
    status: GapStatus
    action: GapAction
    required: bool
    evidence_refs: tuple[str, ...] = ()
    blocked_by: tuple[str, ...] = ()


@dataclass(frozen=True)
class GapReport:
    expected_count: int
    present_count: int
    required_missing_count: int
    completion_ratio: float
    items: tuple[GapItem, ...]

    @property
    def unresolved_paths(self) -> tuple[str, ...]:
        return tuple(item.path for item in self.items if item.status == GapStatus.UNRESOLVED)

    @property
    def missing_paths(self) -> tuple[str, ...]:
        return tuple(item.path for item in self.items if item.status != GapStatus.PRESENT)


def _validate_relative_path(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("Artifact paths must be non-empty strings.")
    if value != value.strip() or value.startswith(("/", "\\")):
        raise ValueError(f"Artifact path must be a clean relative path: {value!r}")
    if re.match(r"^[A-Za-z]:", value):
        raise ValueError(f"Drive-qualified paths are not allowed: {value!r}")
    if "\\" in value:
        raise ValueError("Use forward slashes in manifest paths.")
    path = PurePosixPath(value)
    if path.is_absolute() or path.as_posix() in {".", ".."} or any(part in {"", ".", ".."} for part in path.parts):
        raise ValueError(f"Unsafe or non-canonical relative path: {value!r}")
    if path.as_posix() != value:
        raise ValueError(f"Artifact path is not canonical: {value!r}")
    return value


def _validate_refs(refs: tuple[str, ...], field_name: str) -> None:
    if not isinstance(refs, tuple):
        raise TypeError(f"{field_name} must be a tuple of evidence references.")
    if any(not isinstance(ref, str) or not ref.strip() for ref in refs):
        raise ValueError(f"{field_name} must contain non-empty strings.")
    if len(set(refs)) != len(refs):
        raise ValueError(f"{field_name} cannot contain duplicate references.")


def analyze_project_gaps(
    requirements: Iterable[ArtifactRequirement],
    observed_paths: Iterable[str],
) -> GapReport:
    """Compare expected artifacts with an observed inventory.

    Classification precedence for a missing required artifact:
    1. recovery_refs present -> RECOVERABLE
    2. specification_refs present -> RECONSTRUCTABLE
    3. otherwise -> UNRESOLVED

    Missing dependencies are reported as blockers. A plan is not an
    authorization to create or execute anything.
    """
    requirement_list = tuple(requirements)
    observed = {_validate_relative_path(path) for path in observed_paths}

    by_path: dict[str, ArtifactRequirement] = {}
    for requirement in requirement_list:
        if not isinstance(requirement, ArtifactRequirement):
            raise TypeError("requirements must contain ArtifactRequirement instances.")
        if not isinstance(requirement.required, bool):
            raise TypeError("required must be a boolean.")
        path = _validate_relative_path(requirement.path)
        if path in by_path:
            raise ValueError(f"Duplicate artifact requirement: {path}")
        _validate_refs(requirement.recovery_refs, "recovery_refs")
        _validate_refs(requirement.specification_refs, "specification_refs")
        if not isinstance(requirement.depends_on, tuple):
            raise TypeError("depends_on must be a tuple of relative artifact paths.")
        dependencies = tuple(_validate_relative_path(dep) for dep in requirement.depends_on)
        if len(set(dependencies)) != len(dependencies):
            raise ValueError(f"Duplicate dependencies for {path}")
        if path in dependencies:
            raise ValueError(f"An artifact cannot depend on itself: {path}")
        by_path[path] = requirement

    items: list[GapItem] = []
    for path, requirement in by_path.items():
        if path in observed:
            items.append(GapItem(path, GapStatus.PRESENT, GapAction.NONE, requirement.required))
            continue

        blocked_by = tuple(dep for dep in requirement.depends_on if dep not in observed)
        if not requirement.required:
            status = GapStatus.OPTIONAL_MISSING
            action = GapAction.REVIEW_OPTIONAL
            refs: tuple[str, ...] = ()
        elif requirement.recovery_refs:
            status = GapStatus.RECOVERABLE
            action = GapAction.RECOVER_FROM_SOURCE
            refs = requirement.recovery_refs
        elif requirement.specification_refs:
            status = GapStatus.RECONSTRUCTABLE
            action = GapAction.RECONSTRUCT_FROM_SPECIFICATION
            refs = requirement.specification_refs
        else:
            status = GapStatus.UNRESOLVED
            action = GapAction.REQUEST_EVIDENCE_OR_INPUT
            refs = ()

        items.append(
            GapItem(
                path=path,
                status=status,
                action=action,
                required=requirement.required,
                evidence_refs=refs,
                blocked_by=blocked_by,
            )
        )

    required_items = tuple(item for item in items if item.required)
    present_required = sum(item.status == GapStatus.PRESENT for item in required_items)
    completion = present_required / len(required_items) if required_items else 1.0
    required_missing = sum(item.status != GapStatus.PRESENT for item in required_items)

    return GapReport(
        expected_count=len(by_path),
        present_count=sum(item.status == GapStatus.PRESENT for item in items),
        required_missing_count=required_missing,
        completion_ratio=completion,
        items=tuple(items),
    )
