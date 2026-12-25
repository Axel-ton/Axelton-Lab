# Roadmap

## Phase 0 — Repository foundation
- [x] Python package layout and project metadata
- [x] Micro-action and workflow data models
- [x] Workflow validation
- [x] SHA-256 provenance primitive
- [x] Basic music metadata model
- [x] Starter tests and CI

## Phase 1 — Mission-coherent learning foundation
- [x] Concise mission tags with ten-word limit
- [x] Preserve full objective, constraints, and completion criteria
- [x] Detect missing knowledge dimensions
- [x] Assemble supporting specialist roles around one mission
- [x] Build deterministic multi-role prompt
- [x] Define provider-neutral retrieval and provenance contracts
- [x] Record source hashes and explicit knowledge review states
- [x] Append-only JSONL mission memory indexed by tag
- [x] Capability registry separating discovery, validation, and permission grants
- [x] Lightweight concept matching with early retrieval threshold
- [x] Cross-project knowledge links with evidence-backed validation state
- [x] Provisional method-transfer assessment and heuristic confidence
- [x] Repeat-cost ledger separating one-time and recurring resources
- [x] Convergence engine connecting concept retrieval, project links, and method transfer
- [ ] Connect approved live knowledge providers
- [ ] Add authenticated memory access controls and concurrent-write safety
- [ ] Add retrieval ranking, deduplication, and supersession

## Phase 2 — Reliable local workflow engine
- [ ] Explicit workflow lifecycle and state transitions
- [ ] SQLite persistence and append-only event records
- [ ] JSON import/export with schema versioning
- [ ] Idempotency keys and deterministic replay tests

## Phase 3 — Human-AI collaboration
- [ ] Provider-neutral model adapter protocol
- [ ] Prompt and response records with source references
- [ ] Human review and approval checkpoints
- [ ] Cost, rate-limit, and timeout accounting

## Phase 4 — Creative production and metadata
- [ ] Track/asset catalog and metadata validation rules
- [ ] Batch metadata intake and export
- [ ] Rights, contributor, and license fields
- [ ] Optional distribution-platform adapters

## Phase 5 — Automation and integrations
- [ ] Connector permission model
- [ ] Dry-run mode and action previews
- [ ] Audit logs for every external side effect
- [ ] Integration tests using mocked services
- [ ] InfomercialBot adapter contract and pinned-engine integration

## Release rule

A roadmap checkbox is marked complete only when code, tests, and documentation support the capability. Tests for this increment are run locally; repository CI status must be checked independently before merge.
