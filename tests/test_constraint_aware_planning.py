import pytest

from axelton_lab.cost_learning import ResourceVector
from axelton_lab.planning import (
    ApprovalRequest,
    ConstraintSet,
    Feasibility,
    PlanTier,
    ResourceCondition,
    ResourceObservation,
    ScopeDelta,
    TaskStep,
    TierName,
    assess_tier,
    customer_scope_notice,
    estimate_schedule,
    reconcile_scope,
)


def test_resource_reuse_requires_fit_and_safety():
    good=ResourceObservation("rim-1","Existing rim",ResourceCondition.GOOD,True,True,("inspection:rim-1",))
    unknown=ResourceObservation("rim-2","Uninspected rim")
    unsafe=ResourceObservation("rim-3","Rim",ResourceCondition.GOOD,True,False)
    assert good.reusable
    assert not unknown.reusable
    assert not unsafe.reusable

def test_scope_delta_omits_unneeded_steps_and_finds_added_work():
    delta=reconcile_scope(
        ("remove tire from rim","mount replacement tire","balance wheel"),
        ("inspect rim","mount replacement tire","balance wheel"),
        (ResourceObservation("rim-1","Rim",ResourceCondition.GOOD,True,True,("inspection:rim-1",)),),
    )
    assert delta==ScopeDelta(
        omitted_steps=("remove tire from rim",),added_steps=("inspect rim",),
        unchanged_steps=("mount replacement tire","balance wheel"),
        resource_reuse_candidates=("rim-1",),
    )

def test_parallel_tasks_use_critical_path_not_total_sum():
    steps=(TaskStep("a","Inspect",5,8),TaskStep("b","Research",10,15),TaskStep("c","Prepare",4,6,("a","b")))
    result=estimate_schedule(steps)
    assert result.minimum_seconds==14
    assert result.maximum_seconds==21
    assert result.critical_path==("b","c")

def test_schedule_rejects_missing_dependency_and_cycle():
    with pytest.raises(ValueError,match="Unknown dependencies"):
        estimate_schedule((TaskStep("a","A",1,1,("missing",)),))
    with pytest.raises(ValueError,match="cycle"):
        estimate_schedule((TaskStep("a","A",1,1,("b",)),TaskStep("b","B",1,1,("a",))))

def make_tier(minimum=5,maximum=8,safe=True,accepted=True,cost=100):
    return PlanTier(
        name=TierName.BASIC,outcome="Meet acceptance criteria",meets_acceptance=accepted,
        safety_verified=safe,quality_notes="Baseline quality",
        lifecycle_notes="Service life requires verification",
        estimated_resources=ResourceVector(money_minor_units=cost),
        steps=(TaskStep("work","Complete work",minimum,maximum),),
        verification_refs=("evidence:acceptance-and-safety",),
    )

def test_deadline_assessment_has_four_states():
    assert assess_tier(make_tier(),ConstraintSet(deadline_seconds=8)).feasibility==Feasibility.FEASIBLE
    assert assess_tier(make_tier(),ConstraintSet(deadline_seconds=6)).feasibility==Feasibility.CONDITIONAL
    assert assess_tier(make_tier(),ConstraintSet(deadline_seconds=4)).feasibility==Feasibility.INFEASIBLE
    assert assess_tier(make_tier(safe=False),ConstraintSet(deadline_seconds=100)).feasibility==Feasibility.UNVERIFIED

def test_budget_is_hard_constraint():
    assert assess_tier(make_tier(cost=101),ConstraintSet(budget_minor_units=100)).feasibility==Feasibility.INFEASIBLE

def test_customer_notice_is_draft_and_requests_approval():
    request=ApprovalRequest(
        mission_id="mission-1",
        scope_delta=ScopeDelta(omitted_steps=("unneeded removal",),added_steps=("inspect fit",)),
        reason="Inspection found an unnecessary step in the original estimate.",
        revised_time_seconds=600,revised_cost_minor_units=2500,
    )
    notice=customer_scope_notice(request)
    assert "Please approve or decline" in notice
    assert "No unapproved scope changes" in notice

def test_hard_and_quality_constraints_must_be_explicitly_verified():
    constraints=ConstraintSet(
        hard_constraints=("no structural damage",),
        quality_requirements=("manufacturer specification met",),
    )
    tier=make_tier()
    assert assess_tier(tier,constraints).feasibility==Feasibility.UNVERIFIED
    verified=PlanTier(
        **{**tier.__dict__,
           "verified_hard_constraints":("no structural damage",),
           "verified_quality_requirements":("manufacturer specification met",),
           "verification_refs":("evidence:verified-constraints",)}
    )
    assert assess_tier(verified,constraints).feasibility==Feasibility.FEASIBLE

def test_multi_tier_assessment_rejects_duplicate_names():
    from axelton_lab.planning import assess_tiers
    with pytest.raises(ValueError,match="unique"):
        assess_tiers((make_tier(),make_tier()),ConstraintSet())

def test_empty_plan_tier_is_unverified():
    tier=PlanTier(
        name=TierName.BASIC,outcome="No tasks",meets_acceptance=True,safety_verified=True,
        quality_notes="",lifecycle_notes="",estimated_resources=ResourceVector(),
        steps=(),
    )
    assert assess_tier(tier,ConstraintSet()).feasibility==Feasibility.UNVERIFIED

def test_resource_reuse_requires_evidence_reference():
    no_evidence=ResourceObservation("rim-4","Inspected rim",ResourceCondition.GOOD,True,True)
    assert not no_evidence.reusable
