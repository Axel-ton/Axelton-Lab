# Axelton Lab

A human-AI co-pilot foundation for cross-domain micro-action workflows, creative production, and metadata-driven automation.

The repository starts with a small, provider-neutral Python core. It is intentionally a **scaffold**, not a claim that every planned integration is already implemented.

## What exists now

- Typed micro-action and workflow records.
- Draft workflow construction and validation.
- SHA-256 file hashing and a basic JSON provenance manifest.
- A descriptive music-track metadata model with basic validation.
- Mission tags limited to ten words, preserved alongside the full objective.
- Knowledge-gap detection and deterministic multi-role prompt construction.
- Provider-neutral knowledge retrieval contracts with source hashes and explicit review states.
- Append-only JSONL mission memory indexed by concise tags.
- A descriptive capability registry that separates discovery, validation, and permission grants.
- Lightweight concept matching with an early retrieval threshold.
- Cross-project knowledge links with provenance and validation states.
- Reusable-method transfer assessments with a heuristic confidence signal.
- Repeat-cost observations that separate one-time discovery/setup from recurring work.
- A convergence engine that connects concept matches, cross-project links, and method-transfer assessments.
- Constraint-aware resource inspection records, scope reconciliation, dependency-based deadline estimates, plan-tier assessment, and customer notice drafts.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest -q
axelton-lab status
```

On Windows, activate the virtual environment with `.venv\\Scripts\\activate`.

## Repository layout

```text
.
├── .github/workflows/tests.yml
├── docs/
│   ├── ARCHITECTURE.md
│   ├── CROSS_DOMAIN_LEARNING.md
│   ├── MISSION_LEARNING_LOOP.md
│   ├── CONSTRAINT_AWARE_PLANNING.md
│   └── ROADMAP.md
├── src/axelton_lab/
│   ├── capabilities.py
│   ├── cli.py
│   ├── concept_index.py
│   ├── cost_learning.py
│   ├── knowledge.py
│   ├── knowledge_links.py
│   ├── memory.py
│   ├── method_transfer.py
│   ├── mission.py
│   ├── planning.py
│   ├── research_convergence.py
│   ├── models.py
│   ├── music.py
│   ├── provenance.py
│   └── workflows.py
├── tests/
│   ├── test_core.py
│   ├── test_cross_domain_learning.py
│   ├── test_mission_learning_loop.py
│   └── test_constraint_aware_planning.py
└── pyproject.toml
```

## Design principles

1. The original mission remains the controlling objective.
2. A concise tag is a retrieval key, never a replacement for the full instruction.
3. Specialist roles address knowledge gaps; they do not redefine the mission.
4. Retrieved information is untrusted until reviewed and corroborated.
5. Capability discovery does not grant installation or execution authority.
6. Consequential external actions require a separate, explicit authorization layer.
7. Cross-project reuse preserves source lineage and validation status.
8. Resource comparisons use verified, context-matched outcomes and separate units.
9. Mark capabilities complete only when implementation, tests, and documentation agree.

See [Architecture](docs/ARCHITECTURE.md), [Mission Learning Loop](docs/MISSION_LEARNING_LOOP.md), [Cross-Domain Learning](docs/CROSS_DOMAIN_LEARNING.md), [Constraint-Aware Planning](docs/CONSTRAINT_AWARE_PLANNING.md), and [Roadmap](docs/ROADMAP.md).

## Current limitations

This increment does not connect to live web search or an LLM provider, execute role agents, install or run discovered tools, provide authenticated approvals, inspect physical resources automatically, research external benchmarks, or implement durable concurrent-write locking and semantic search. Constraint-aware planning uses supplied inspection observations and declared task-duration ranges; it does not execute work or send customer notices. The JSONL memory and cost stores are application-level append interfaces, not hardened WORM storage. Concept matching is lexical, confidence is heuristic, and no code self-modification is enabled. These require separate design, permission boundaries, and tests.

## License

- Source code: [MIT License](LICENSE).
- Documentation and creative materials: [CC BY-NC 4.0](LICENSE-CC-BY-NC.txt), where applicable.

The license of an individual asset or directory should be checked before reuse.
