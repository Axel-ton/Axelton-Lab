# Axelton Lab

A human-directed AI copilot for cross-domain micro-action workflows, creativity, productivity, music production, metadata-driven automation, and controlled AI experimentation.

Axelton Lab is designed to help a person turn a goal into small, reviewable actions. The system can analyze, recommend, draft, organize, and prepare. **Consequential actions remain under explicit human control.**

## Core principles

- **Human-directed:** AI recommendations are not execution authority.
- **Micro-action workflows:** break larger goals into bounded, understandable steps.
- **Traceability:** preserve task inputs, proposed actions, approvals, evidence references, outputs, timestamps, and errors.
- **Modular:** keep domain capabilities isolated and independently testable.
- **Least privilege:** integrations receive only the permissions required for a specific operation.
- **Safe by default:** no automatic publishing, payments, deletion, messaging, or account changes.

## Repository map

- `core/` — orchestration, task lifecycle, context, and workflow state.
- `copilot/` — intent parsing, micro-actions, recommendations, and feedback.
- `modules/` — creativity, music, metadata, productivity, and evidence-driven project gap analysis.
- `integrations/` — provider-neutral AI and external-service contracts.
- `data/` — record schemas and storage interfaces.
- `security/` — permission checks, secret-handling policy, and audit events.
- `tests/` — behavior and permission tests.
- `docs/` — architecture, security baseline, and project gap analysis.
- `scripts/` — reviewed developer and maintenance scripts.

See [Architecture](docs/architecture.md), [Security Baseline](docs/security-baseline.md), and [Project Gap Analysis](docs/project-gap-analysis.md).

## Quick start

Python 3.11 or newer:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

The current scaffold intentionally selects no production database, AI vendor, cloud runtime, or external account integration. Those are separate implementation decisions requiring review.

## Distribution and data boundary

This repository is a public-facing scaffold for isolated, versioned components. Do not commit private-core architecture, proprietary workflows, private datasets, signing keys, credentials, or unrelated project internals. HAKUMADI and other private systems are not dependencies of this scaffold.

Do not add personal, customer, or private creative data without documented rights, consent, and an explicit data-handling decision.

## Licensing

- Code and automation scripts are licensed under the MIT License in [MIT License](MIT%20License).
- Documentation and future media/sample assets are covered by [CC BY-NC 4.0](LICENSE-CC-BY-NC.txt), where applicable.

Review the relevant license before reusing repository materials.
