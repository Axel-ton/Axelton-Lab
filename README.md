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
- Starter tests and GitHub Actions CI.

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
│   ├── MISSION_LEARNING_LOOP.md
│   └── ROADMAP.md
├── src/axelton_lab/
│   ├── capabilities.py
│   ├── cli.py
│   ├── knowledge.py
│   ├── memory.py
│   ├── mission.py
│   ├── models.py
│   ├── music.py
│   ├── provenance.py
│   └── workflows.py
├── tests/
│   ├── test_core.py
│   └── test_mission_learning_loop.py
└── pyproject.toml
```

## Design principles

1. The original mission remains the controlling objective.
2. A concise tag is a retrieval key, never a replacement for the full instruction.
3. Specialist roles address knowledge gaps; they do not redefine the mission.
4. Retrieved information is untrusted until reviewed and corroborated.
5. Capability discovery does not grant installation or execution authority.
6. Consequential external actions require a separate, explicit authorization layer.
7. Mark capabilities complete only when implementation, tests, and documentation agree.

See [Architecture](docs/ARCHITECTURE.md), [Mission Learning Loop](docs/MISSION_LEARNING_LOOP.md), and [Roadmap](docs/ROADMAP.md).

## Current limitations

This increment does not connect to live web search or an LLM provider, execute role agents, install or run discovered tools, provide authenticated approvals, or implement durable concurrent-write locking and semantic search. The JSONL memory store is append-only through its application interface, not a hardened WORM storage system. These require separate design, permission boundaries, and tests.

## License

- Source code: [MIT License](LICENSE).
- Documentation and creative materials: [CC BY-NC 4.0](LICENSE-CC-BY-NC.txt), where applicable.

The license of an individual asset or directory should be checked before reuse.
