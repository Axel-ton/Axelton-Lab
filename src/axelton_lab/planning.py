"""Constraint-aware scope reconciliation and deadline planning."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import StrEnum
from uuid import uuid4

from .cost_learning import ResourceVector


class ResourceCondition(StrEnum):
    UNKNOWN="unknown"
    GOOD="good"
    DEGRADED="degraded"
    FAILED="failed"

@dataclass(frozen=True)
class ResourceObservation:
    """Inspection result; reuse requires affirmative fit and safety checks."""
    resource_id: str
    description: str
    condition: ResourceCondition=ResourceCondition.UNKNOWN
    fit_for_requirement: bool | None=None
    safety_verified: bool=False
    evidence_refs: tuple[str,...]=()
    def __post_init__(self):
        if not self.resource_id.strip() or not self.description.strip():
            raise ValueError("A resource observation requires an ID and description.")
    @property
    def reusable(self)->bool:
        return (self.condition==ResourceCondition.GOOD and self.fit_for_requirement is True and self.safety_verified and bool(self.evidence_refs))

@dataclass(frozen=True)
class ConstraintSet:
    deadline_seconds: float | None=None
    budget_minor_units: int | None=None
    hard_constraints: tuple[str,...]=()
    quality_requirements: tuple[str,...]=()
    def __post_init__(self):
        if self.deadline_seconds is not None and (not math.isfinite(self.deadline_seconds) or self.deadline_seconds<0):
            raise ValueError("Deadline must be finite and non-negative.")
        if self.budget_minor_units is not None and self.budget_minor_units<0:
            raise ValueError("Budget must be non-negative.")

@dataclass(frozen=True)
class ScopeDelta:
    omitted_steps: tuple[str,...]=()
    added_steps: tuple[str,...]=()
    unchanged_steps: tuple[str,...]=()
    resource_reuse_candidates: tuple[str,...]=()

def reconcile_scope(expected_steps: tuple[str,...], required_steps: tuple[str,...], resources: tuple[ResourceObservation,...]=())->ScopeDelta:
    """Compare expected work with inspected requirements; never assume reuse suitability."""
    expected=tuple(dict.fromkeys(s.strip() for s in expected_steps if s.strip()))
    required=tuple(dict.fromkeys(s.strip() for s in required_steps if s.strip()))
    e,r=set(expected),set(required)
    return ScopeDelta(
        omitted_steps=tuple(s for s in expected if s not in r),
        added_steps=tuple(s for s in required if s not in e),
        unchanged_steps=tuple(s for s in expected if s in r),
        resource_reuse_candidates=tuple(x.resource_id for x in resources if x.reusable),
    )

@dataclass(frozen=True)
class TaskStep:
    step_id: str
    title: str
    duration_min_seconds: float
    duration_max_seconds: float
    depends_on: tuple[str,...]=()
    def __post_init__(self):
        if not self.step_id.strip() or not self.title.strip():
            raise ValueError("Each task step requires an ID and title.")
        vals=(self.duration_min_seconds,self.duration_max_seconds)
        if any(not math.isfinite(v) or v<0 for v in vals):
            raise ValueError("Step durations must be finite and non-negative.")
        if self.duration_min_seconds>self.duration_max_seconds:
            raise ValueError("Minimum duration cannot exceed maximum duration.")

@dataclass(frozen=True)
class ScheduleEstimate:
    minimum_seconds: float
    maximum_seconds: float
    critical_path: tuple[str,...]

def estimate_schedule(steps: tuple[TaskStep,...])->ScheduleEstimate:
    """Estimate elapsed time from the longest dependency path, not total task sum."""
    by_id={s.step_id:s for s in steps}
    if len(by_id)!=len(steps):
        raise ValueError("Task step IDs must be unique.")
    for step in steps:
        missing=set(step.depends_on)-by_id.keys()
        if missing:
            raise ValueError(f"Unknown dependencies for {step.step_id}: {sorted(missing)}")
    visiting=set()
    memo={}
    def visit(step_id):
        if step_id in visiting:
            raise ValueError("Task dependencies contain a cycle.")
        if step_id in memo:
            return memo[step_id]
        visiting.add(step_id)
        step=by_id[step_id]
        parents=[visit(p) for p in step.depends_on]
        if parents:
            min_parent=max(parents,key=lambda x:x[0])
            max_parent=max(parents,key=lambda x:x[1])
            result=(min_parent[0]+step.duration_min_seconds,max_parent[1]+step.duration_max_seconds,max_parent[2]+(step_id,))
        else:
            result=(step.duration_min_seconds,step.duration_max_seconds,(step_id,))
        visiting.remove(step_id)
        memo[step_id]=result
        return result
    if not steps:
        return ScheduleEstimate(0.0,0.0,())
    paths=[visit(s.step_id) for s in steps]
    longest=max(paths,key=lambda x:x[1])
    return ScheduleEstimate(max(x[0] for x in paths),longest[1],longest[2])

class TierName(StrEnum):
    BASIC="basic"
    ENHANCED="enhanced"
    MAXIMUM="maximum"
class Feasibility(StrEnum):
    FEASIBLE="feasible"
    CONDITIONAL="conditional"
    INFEASIBLE="infeasible"
    UNVERIFIED="unverified"

@dataclass(frozen=True)
class PlanTier:
    name: TierName
    outcome: str
    meets_acceptance: bool
    safety_verified: bool
    quality_notes: str
    lifecycle_notes: str
    estimated_resources: ResourceVector
    steps: tuple[TaskStep,...]
    risk_notes: tuple[str,...]=()
    dependencies: tuple[str,...]=()
    exclusions: tuple[str,...]=()
    upgrade_path: str=""
    verified_hard_constraints: tuple[str,...]=()
    verified_quality_requirements: tuple[str,...]=()
    verification_refs: tuple[str,...]=()

@dataclass(frozen=True)
class TierAssessment:
    tier: PlanTier
    schedule: ScheduleEstimate
    feasibility: Feasibility
    reason: str

def assess_tier(tier: PlanTier,constraints: ConstraintSet)->TierAssessment:
    schedule=estimate_schedule(tier.steps)
    if not tier.steps:
        return TierAssessment(tier,schedule,Feasibility.UNVERIFIED,"A plan tier must contain at least one task step.")
    hard_ok=set(constraints.hard_constraints).issubset(tier.verified_hard_constraints)
    quality_ok=set(constraints.quality_requirements).issubset(tier.verified_quality_requirements)
    evidence_ok=bool(tier.verification_refs)
    if not tier.meets_acceptance or not tier.safety_verified or not hard_ok or not quality_ok or not evidence_ok:
        return TierAssessment(tier,schedule,Feasibility.UNVERIFIED,"Acceptance, safety, hard constraints, quality requirements, or supporting evidence are unverified.")
    if constraints.budget_minor_units is not None and tier.estimated_resources.money_minor_units>constraints.budget_minor_units:
        return TierAssessment(tier,schedule,Feasibility.INFEASIBLE,"Estimated monetary cost exceeds the stated budget.")
    if constraints.deadline_seconds is None:
        return TierAssessment(tier,schedule,Feasibility.FEASIBLE,"No deadline constraint supplied.")
    if schedule.minimum_seconds>constraints.deadline_seconds:
        return TierAssessment(tier,schedule,Feasibility.INFEASIBLE,"Even the optimistic critical-path estimate exceeds the deadline.")
    if schedule.maximum_seconds>constraints.deadline_seconds:
        return TierAssessment(tier,schedule,Feasibility.CONDITIONAL,"Only the optimistic duration range fits the deadline.")
    return TierAssessment(tier,schedule,Feasibility.FEASIBLE,"The conservative critical-path estimate fits the deadline.")

@dataclass(frozen=True)
class ApprovalRequest:
    mission_id: str
    scope_delta: ScopeDelta
    reason: str
    revised_time_seconds: float | None=None
    revised_cost_minor_units: int | None=None
    request_id: str=field(default_factory=lambda:str(uuid4()))
    def __post_init__(self):
        if not self.mission_id.strip() or not self.reason.strip():
            raise ValueError("Approval requests require a mission ID and reason.")
        if self.revised_time_seconds is not None and (not math.isfinite(self.revised_time_seconds) or self.revised_time_seconds<0):
            raise ValueError("Revised time must be finite and non-negative.")
        if self.revised_cost_minor_units is not None and self.revised_cost_minor_units<0:
            raise ValueError("Revised cost must be non-negative.")

class ApprovalStatus(StrEnum):
    PENDING="pending"
    APPROVED="approved"
    REJECTED="rejected"

@dataclass(frozen=True)
class ApprovalDecision:
    request_id: str
    status: ApprovalStatus
    decided_by: str
    decided_at: str

def customer_scope_notice(request: ApprovalRequest)->str:
    """Generate a reviewable draft; this function does not send it or record approval."""
    omitted=", ".join(request.scope_delta.omitted_steps) or "None identified"
    added=", ".join(request.scope_delta.added_steps) or "None identified"
    time=request.revised_time_seconds if request.revised_time_seconds is not None else "Not yet estimated"
    cost=request.revised_cost_minor_units if request.revised_cost_minor_units is not None else "Not yet estimated"
    return (
        "Project scope update for review\n\n"
        f"Reason for the update: {request.reason}\n"
        f"Work no longer expected to be necessary: {omitted}\n"
        f"Additional work identified: {added}\n"
        f"Revised estimated time (seconds): {time}\n"
        f"Revised estimated cost (minor currency units): {cost}\n\n"
        "Please approve or decline this revised scope before additional work or charges proceed. "
        "No unapproved scope changes or additional charges will be made."
    )


def assess_tiers(tiers: tuple[PlanTier, ...], constraints: ConstraintSet) -> tuple[TierAssessment, ...]:
    """Assess a set of named alternatives against the same constraints."""
    names = [tier.name for tier in tiers]
    if len(set(names)) != len(names):
        raise ValueError("Plan tier names must be unique.")
    return tuple(assess_tier(tier, constraints) for tier in tiers)
