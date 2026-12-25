from axelton_lab.concept_index import Concept, ConceptIndex
from axelton_lab.cost_learning import CostObservation, JsonlCostLedger, ResourceVector
from axelton_lab.knowledge_links import (
    KnowledgeLink,
    KnowledgeLinkIndex,
    LinkRelation,
    LinkStatus,
)
from axelton_lab.method_transfer import (
    MethodValidation,
    ReusableMethod,
    TransferStatus,
    evaluate_method_transfer,
)


def make_concept_index():
    return ConceptIndex([
        Concept("object", "object", ("bolt", "fastener"), ("mechanical", "inventory")),
        Concept("tool", "tool", ("wrench", "socket"), ("mechanical",)),
        Concept("material", "material", ("steel", "aluminum"), ("materials",)),
        Concept("corrosion", "corrosion", ("rust", "oxidation"), ("chemistry",)),
        Concept("torque", "torque", ("turning force",), ("physics", "mechanical")),
    ])


def test_two_of_five_concepts_are_enough_to_retrieve_early():
    result = make_concept_index().match(
        ("object", "tool", "material", "corrosion", "torque"),
        "Find the bolt and choose a wrench.",
        minimum_matches=2,
    )
    assert result.retrieval_eligible is True
    assert result.matched_concepts == ("object", "tool")
    assert result.not_checked == ("material", "corrosion", "torque")
    assert result.coverage_floor == 0.4


def test_concept_threshold_is_not_execution_authority():
    result = make_concept_index().match(
        ("object", "tool", "material"), "bolt wrench", minimum_matches=2
    )
    assert result.retrieval_eligible
    # The concept index only returns a retrieval candidate; it has no execution API.


def test_knowledge_links_preserve_project_lineage_and_validation():
    index = KnowledgeLinkIndex()
    proposed = KnowledgeLink(
        source_project="research-a", source_concept_id="object-location",
        target_project="research-b", target_concept_id="inventory-location",
        relation=LinkRelation.SHARED_CONCEPT,
    )
    transfer = KnowledgeLink(
        source_project="research-b", source_concept_id="tool-selection",
        target_project="axelton-lab", target_concept_id="method-selection",
        relation=LinkRelation.METHOD_TRANSFER,
        evidence_refs=("test:transfer-01",), status=LinkStatus.VALIDATED,
    )
    index.add(proposed)
    index.add(transfer)
    assert index.for_concept("tool-selection") == (transfer,)
    assert index.validated_method_transfers("tool-selection") == (transfer,)
    assert index.validated_method_transfers("object-location") == ()


def test_validated_knowledge_link_requires_evidence():
    try:
        KnowledgeLink(
            source_project="a", source_concept_id="x",
            target_project="b", target_concept_id="y",
            relation=LinkRelation.METHOD_TRANSFER, status=LinkStatus.VALIDATED,
        )
    except ValueError as exc:
        assert "evidence reference" in str(exc)
    else:
        raise AssertionError("Validated link without evidence was accepted.")


def test_two_matches_allow_provisional_method_retrieval_but_not_execution():
    method = ReusableMethod(
        title="Basic fastener inspection",
        source_project="mechanical-research",
        concept_ids=("object", "tool", "material", "corrosion", "torque"),
        steps=("Identify the fastener.", "Confirm the correct tool."),
        required_context=("load_secured", "material_confirmed"),
        validation=MethodValidation.UNVALIDATED,
    )
    result = evaluate_method_transfer(
        method,
        mission_concepts={"object", "tool"},
        known_context={"load_secured": "true"},
        minimum_matches=2,
    )
    assert result.retrieval_eligible is True
    assert result.can_propose is True
    assert result.status == TransferStatus.NEEDS_CONTEXT
    assert result.missing_context == ("material_confirmed",)
    assert result.confidence_is_heuristic is True
    assert result.confidence_score < 0.5
    assert result.execution_authorized is False


def test_rejected_method_is_never_proposed():
    method = ReusableMethod(
        title="Rejected method", source_project="research-a",
        concept_ids=("object", "tool"), steps=("Do not use.",),
        validation=MethodValidation.REJECTED,
    )
    result = evaluate_method_transfer(
        method, mission_concepts={"object", "tool"}, known_context={}
    )
    assert result.status == TransferStatus.REJECTED
    assert result.can_propose is False
    assert result.execution_authorized is False


def test_cost_learning_compares_only_verified_repeats_in_same_context(tmp_path):
    ledger = JsonlCostLedger(tmp_path / "costs" / "runs.jsonl")
    ledger.append(CostObservation(
        mission_family="retrieve-object", method_id="method-a",
        context_fingerprint="kitchen-v1",
        predicted_run_cost=ResourceVector(time_seconds=15, energy_units=10),
        actual_run_cost=ResourceVector(time_seconds=18, energy_units=12),
        outcome_verified=True,
        discovery_cost=ResourceVector(compute_units=4),
        setup_cost=ResourceVector(time_seconds=20),
    ))
    ledger.append(CostObservation(
        mission_family="retrieve-object", method_id="method-a",
        context_fingerprint="kitchen-v1",
        predicted_run_cost=ResourceVector(time_seconds=10, energy_units=7),
        actual_run_cost=ResourceVector(time_seconds=9, energy_units=6),
        outcome_verified=False,
    ))
    ledger.append(CostObservation(
        mission_family="retrieve-object", method_id="method-a",
        context_fingerprint="kitchen-v1",
        predicted_run_cost=ResourceVector(time_seconds=10, energy_units=7),
        actual_run_cost=ResourceVector(time_seconds=8, energy_units=5),
        outcome_verified=True,
    ))
    summary = ledger.summarize(
        mission_family="retrieve-object", method_id="method-a",
        context_fingerprint="kitchen-v1",
    )
    assert summary is not None
    assert summary.verified_run_count == 2
    assert summary.first_verified_run.energy_units == 12
    assert summary.latest_verified_run.energy_units == 5
    assert summary.savings_first_to_latest.energy_units == 7
    assert summary.average_verified_run.energy_units == 8.5
    assert summary.initial_discovery_cost.compute_units == 4
    assert summary.initial_setup_cost.time_seconds == 20


def test_cost_history_does_not_mix_different_contexts(tmp_path):
    ledger = JsonlCostLedger(tmp_path / "costs.jsonl")
    ledger.append(CostObservation(
        mission_family="remove-fastener", method_id="method-a",
        context_fingerprint="dry-steel",
        predicted_run_cost=ResourceVector(time_seconds=10),
        actual_run_cost=ResourceVector(time_seconds=8),
        outcome_verified=True,
    ))
    assert ledger.summarize(
        mission_family="remove-fastener", method_id="method-a",
        context_fingerprint="wet-aluminum",
    ) is None


def test_cost_vector_rejects_negative_or_non_finite_values():
    import pytest

    with pytest.raises(ValueError, match="finite, non-negative"):
        ResourceVector(energy_units=-1)
    with pytest.raises(ValueError, match="finite, non-negative"):
        ResourceVector(time_seconds=float("inf"))

def test_convergence_engine_transfers_butter_logic_to_dry_goods():
    from axelton_lab.research_convergence import ResearchConvergenceEngine

    concepts = ConceptIndex([
        Concept("object", "object", ("butter", "rice", "product", "item")),
        Concept("location", "location", ("pantry", "refrigerator", "shelf")),
        Concept("storage", "storage", ("dry storage", "cold storage")),
        Concept("retrieval", "retrieval", ("find", "locate", "retrieve")),
        Concept("cost", "cost", ("energy", "time", "effort")),
    ])
    method = ReusableMethod(
        title="Locate a stored household item",
        source_project="butter-research",
        concept_ids=("object", "location", "storage", "retrieval", "cost"),
        steps=("Identify the item.", "Use its last confirmed storage location."),
        required_context=("storage_type",),
        validation=MethodValidation.REVIEWED,
    )
    links = KnowledgeLinkIndex()
    link = KnowledgeLink(
        source_project="butter-research",
        source_concept_id="object",
        target_project="dry-goods-research",
        target_concept_id="pantry-item",
        relation=LinkRelation.SHARED_CONCEPT,
    )
    links.add(link)
    engine = ResearchConvergenceEngine(
        concept_index=concepts, knowledge_links=links, methods=(method,)
    )

    candidates = engine.find_candidates(
        "Locate rice in the pantry.",
        known_context={"storage_type": "dry"},
        minimum_matches=2,
    )
    assert len(candidates) == 1
    candidate = candidates[0]
    assert candidate.method.source_project == "butter-research"
    assert candidate.concept_match.matched_concepts == ("object", "location")
    assert candidate.transfer.not_checked_concepts == ("storage", "retrieval", "cost")
    assert candidate.transfer.can_propose is True
    assert candidate.transfer.confidence_score < 0.5
    assert candidate.related_links == (link,)
    assert candidate.transfer.execution_authorized is False

def test_cost_variance_supports_savings_and_overruns_as_signed_values():
    observation = CostObservation(
        mission_family="repeat-task",
        method_id="method-a",
        context_fingerprint="same-context",
        predicted_run_cost=ResourceVector(time_seconds=10, energy_units=8),
        actual_run_cost=ResourceVector(time_seconds=7, energy_units=9),
        outcome_verified=True,
    )
    assert observation.variance.time_seconds == -3
    assert observation.variance.energy_units == 1
