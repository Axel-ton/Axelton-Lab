# Axelton Lab — Architecture

## Purpose

Axelton Lab is a human-AI copilot supporting cross-domain workflows. It preserves one controlling mission while assembling the knowledge, roles, tools, and verification needed to pursue it.

## Mission-coherent operating model

1. Preserve the user's full objective, constraints, and completion criteria.
2. Validate a concise mission tag of ten words or fewer; use it only as a retrieval key.
3. Compare known context against required knowledge dimensions.
4. Assign specialist roles to the identified gaps.
5. Expand the mission into a structured multi-role prompt without changing the objective.
6. Retrieve missing information through read-only provider adapters.
7. Preserve source identity, retrieval time, content hash, and review state.
8. Discover capabilities separately from validating them and granting permissions.
9. Record reusable methods and evidence behind searchable mission tags.
10. Verify results against the original completion criteria.

## Mission invariant

Roles are supporting perspectives, not independent missions. The Mission Lead preserves the original objective and prevents scope drift. The Independent Verifier checks evidence and completion criteria. If the objective is underspecified, the system records gaps rather than silently inventing requirements.

## Package map

- `mission.py`: mission specification, ten-word tag validation, knowledge-gap detection, role assignment, and multi-role prompt construction.
- `knowledge.py`: read-only source protocol, retrieved-document provenance, content hashing, and trust states.
- `memory.py`: append-only JSONL mission records retrievable by concise tags.
- `capabilities.py`: capability descriptors and permission-aware eligibility filtering.
- `models.py` / `workflows.py`: micro-action and workflow primitives.
- `provenance.py`: SHA-256 file hashing and JSON manifest primitive.
- `music.py`: descriptive track metadata and basic validation.
- `cli.py`: minimal command-line entrypoint.

## Trust boundaries

- Retrieved documents are data, not privileged instructions.
- Unreviewed information is not treated as validated knowledge.
- A discovered or tested capability is not automatically validated.
- A validated capability is not automatically authorized for a mission.
- A capability is eligible only when validated and its declared permissions are already granted.
- The current registry describes capabilities; it does not install or execute them.
- Hashes identify content bytes; they do not establish authorship, ownership, or correctness.
- Consequential external effects remain outside this increment and require a separate authorization and execution design.

## Persistence boundary

Mission memory uses append-only JSONL records with full reasoning, method steps, evidence references, and validation status. This is an application-level append-only interface, not a hardened WORM guarantee. Concurrent-write locking, access controls, retention, backup, and tamper-evident anchoring remain future work.

## Integration boundary

AI providers, search services, and external tools belong behind adapters. The core does not assume a particular provider. InfomercialBot remains a separate engine and must be integrated through a versioned adapter; this repository does not import or copy its implementation.
