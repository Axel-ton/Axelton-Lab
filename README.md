# Axelton Lab

A human-AI co-pilot foundation for cross-domain micro-action workflows, creative production, and metadata-driven automation.

The repository starts with a small, provider-neutral Python core. It is intentionally a **scaffold**, not a claim that every planned integration is already implemented.

## What exists now

- Typed micro-action and workflow records.
- Draft workflow construction and validation.
- SHA-256 file hashing and a basic JSON provenance manifest.
- A descriptive music-track metadata model with basic validation.
- A minimal command-line entrypoint.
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
│   └── ROADMAP.md
├── src/axelton_lab/
│   ├── cli.py
│   ├── models.py
│   ├── music.py
│   ├── provenance.py
│   └── workflows.py
├── tests/
│   └── test_core.py
└── pyproject.toml
```

## Design principles

1. Human approval before consequential external actions.
2. Small, inspectable workflow steps rather than opaque automation.
3. Preserve source files and record hashes; never confuse a hash with proof of authorship.
4. Keep AI providers and platform integrations behind adapters.
5. Do not commit credentials, tokens, or private source assets.
6. Mark capabilities complete only when implementation, tests, and documentation agree.

See [Architecture](docs/ARCHITECTURE.md) and [Roadmap](docs/ROADMAP.md).

## Current limitations

The starter package does not call AI APIs, fine-tune models, upload or distribute music, execute shell commands, or provide persistent workflow storage. Those are possible future integrations and require separate design, permission boundaries, and tests.

## License

- Source code: [MIT License](LICENSE).
- Documentation and creative materials: [CC BY-NC 4.0](LICENSE-CC-BY-NC.txt), where applicable.

The license of an individual asset or directory should be checked before reuse.
