# Roadmap

## Phase 0 — Repository foundation
- [x] Python package layout and project metadata
- [x] Micro-action and workflow data models
- [x] Workflow validation
- [x] SHA-256 provenance primitive
- [x] Basic music metadata model
- [x] Starter tests and CI

## Phase 1 — Reliable local workflow engine
- [ ] Explicit workflow lifecycle and state transitions
- [ ] SQLite persistence and append-only event records
- [ ] JSON import/export with schema versioning
- [ ] Idempotency keys and deterministic replay tests

## Phase 2 — Human-AI collaboration
- [ ] Provider-neutral model adapter protocol
- [ ] Prompt and response records with source references
- [ ] Human review and approval checkpoints
- [ ] Cost, rate-limit, and timeout accounting

## Phase 3 — Creative production and metadata
- [ ] Track/asset catalog and metadata validation rules
- [ ] Batch metadata intake and export
- [ ] Rights, contributor, and license fields
- [ ] Optional distribution-platform adapters

## Phase 4 — Automation and integrations
- [ ] Connector permission model
- [ ] Dry-run mode and action previews
- [ ] Audit logs for every external side effect
- [ ] Integration tests using mocked services

## Release rule

A roadmap checkbox is marked complete only when code, tests, and documentation support the capability.
