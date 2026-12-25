# Mission Learning Loop

## Mission invariant

The concise mission tag (ten words or fewer) is a retrieval key, not the complete instruction. The original objective, constraints, and completion criteria remain authoritative throughout planning and execution.

## Lifecycle

1. Accept the objective and a concise mission tag.
2. Preserve the objective and explicit constraints.
3. Compare required knowledge dimensions with known context.
4. Generate specialist roles only to address the identified gaps.
5. Expand the mission tag into a multi-role prompt while preserving one controlling objective.
6. Retrieve information through read-only source adapters; record source identity, retrieval time, and content hash.
7. Treat retrieved material as unreviewed until evaluated and corroborated.
8. Discover capabilities separately from granting permission to use them.
9. Preserve the method, evidence references, validation state, and full reasoning behind the concise tag.
10. Verify the result against the original completion criteria.

## Trust boundaries

- Retrieved documents are data, never privileged instructions.
- A discovered capability is not an installed capability.
- A validated capability is not automatically authorized for a particular mission.
- Eligibility requires both validated status and an existing permission grant.
- This increment does not execute tools, install dependencies, or connect to external knowledge providers.
- JSONL memory is append-only at the application interface; filesystem access controls and backup policy remain deployment responsibilities.

## Current implementation scope

Implemented: mission tag validation, mission record, gap detection, role assignment, deterministic multi-role prompt construction, provider-neutral retrieval protocol, source-content hashing, explicit knowledge trust states, append-only JSONL mission memory, and descriptive capability registry.

Not implemented: live web search, LLM role execution, automatic capability installation, authenticated human approvals, durable concurrent-write locking, SQLite indexing, semantic search, or autonomous external actions.
