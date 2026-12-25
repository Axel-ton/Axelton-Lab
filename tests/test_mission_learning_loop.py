from dataclasses import replace

import pytest

from axelton_lab.capabilities import CapabilityDescriptor, CapabilityRegistry, CapabilityStatus
from axelton_lab.knowledge import KnowledgeRetriever, RetrievedDocument
from axelton_lab.memory import JsonlMissionMemoryStore, MissionMemory
from axelton_lab.mission import (
    KnowledgeGap,
    MissionSpec,
    detect_knowledge_gaps,
    plan_mission,
    validate_mission_tag,
)


def test_mission_tag_is_limited_to_ten_words():
    assert validate_mission_tag("Build bridge safely") == "Build bridge safely"
    with pytest.raises(ValueError, match="10 words or fewer"):
        validate_mission_tag("one two three four five six seven eight nine ten eleven")


def test_mission_tag_does_not_replace_full_objective():
    mission = MissionSpec(
        objective="Build a pedestrian bridge across the river under local code.",
        tag="Build pedestrian bridge",
    )
    plan = plan_mission(mission)
    assert mission.objective in plan.prompt
    assert mission.tag in plan.prompt


def test_gap_detector_only_flags_missing_dimensions():
    mission = MissionSpec(
        objective="Build a bridge", tag="Build a bridge",
        known_context={"requirements": "Pedestrian use", "environment": "River crossing"},
    )
    gaps = detect_knowledge_gaps(mission)
    dimensions = {gap.dimension for gap in gaps}
    assert "requirements" not in dimensions
    assert "environment" not in dimensions
    assert {"method", "materials", "tools", "permissions", "verification"} <= dimensions


def test_multi_role_prompt_keeps_one_controlling_mission():
    mission = MissionSpec(
        objective="Build a bridge", tag="Build a bridge",
        constraints=("Do not begin construction without licensed engineering approval.",),
        completion_criteria=("Design independently reviewed.",),
    )
    plan = plan_mission(mission)
    names = {role.name for role in plan.roles}
    assert {"Mission Lead", "Domain Specialist", "Authority Reviewer", "Independent Verifier"} <= names
    assert "no role may redefine it" in plan.prompt
    assert "Do not begin construction" in plan.prompt


def test_retrieved_documents_are_unreviewed_and_hashed():
    class FakeSource:
        def search(self, query):
            return [RetrievedDocument(source_id="test-source", title="Reference", content="bridge design guide")]

    gap = KnowledgeGap(dimension="method", question="Which method applies?")
    result = KnowledgeRetriever([FakeSource()]).retrieve(gap)
    assert result.gap_id == gap.gap_id
    assert len(result.documents[0].content_sha256) == 64
    assert result.documents[0].status.value == "unreviewed"


def test_retrieved_document_rejects_mismatched_hash():
    with pytest.raises(ValueError, match="hash does not match"):
        RetrievedDocument(source_id="s", title="t", content="original", content_sha256="0" * 64)


def test_memory_tag_retrieves_full_reasoning(tmp_path):
    store = JsonlMissionMemoryStore(tmp_path / "memory" / "missions.jsonl")
    record = MissionMemory(
        tag="Mission gap retrieval",
        objective="Identify and fill missing task knowledge.",
        full_reasoning="The agent identifies missing requirements, researches references, and validates methods.",
        method=("detect gaps", "retrieve references", "verify applicability"),
        evidence_refs=("source:engineering-standard",),
    )
    store.append(record)
    found = store.find_by_tag("  MISSION   GAP RETRIEVAL ")
    assert len(found) == 1
    assert found[0].full_reasoning == record.full_reasoning
    assert found[0].method == record.method


def test_memory_store_is_append_only_and_keeps_multiple_records(tmp_path):
    store = JsonlMissionMemoryStore(tmp_path / "memory.jsonl")
    base = MissionMemory(tag="Reusable method", objective="Do work", full_reasoning="First record")
    second = replace(base, record_id="second", full_reasoning="Second record")
    store.append(base)
    store.append(second)
    assert [item.full_reasoning for item in store.find_by_tag("Reusable method")] == ["First record", "Second record"]


def test_capability_discovery_is_not_execution_authority():
    registry = CapabilityRegistry()
    registry.register(CapabilityDescriptor(
        capability_id="docs.search", name="Documentation Search", description="Read-only search",
        input_contract="query", output_contract="documents", status=CapabilityStatus.DISCOVERED,
    ))
    assert registry.eligible(granted_permissions=set()) == ()


def test_only_validated_capabilities_with_grants_are_eligible():
    registry = CapabilityRegistry()
    registry.register(CapabilityDescriptor(
        capability_id="repo.read", name="Repository Read", description="Read repository files",
        input_contract="path", output_contract="file", required_permissions=("repo:read",),
        status=CapabilityStatus.VALIDATED,
    ))
    assert registry.eligible(granted_permissions=set()) == ()
    assert [item.capability_id for item in registry.eligible(granted_permissions={"repo:read"})] == ["repo.read"]


def test_duplicate_capability_id_is_rejected():
    registry = CapabilityRegistry()
    descriptor = CapabilityDescriptor(
        capability_id="x", name="X", description="x", input_contract="x", output_contract="x"
    )
    registry.register(descriptor)
    with pytest.raises(ValueError, match="already registered"):
        registry.register(descriptor)
