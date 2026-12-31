# Eric Wesley Axelton

**Founder & Technical Architect | Get-It, Got It, Gone! LLC**

I develop human-directed AI workflows, evidence and provenance tooling, applied technology concepts, and creative systems. This portfolio brings those efforts together with an emphasis on clear architecture, responsible implementation, verifiable results, and practical collaboration.

I have been steadily organizing, refining, documenting, and advancing this work while raising the standard of its technical and professional presentation. Thank you for your patience as that work continues.

**Areas of focus:** AI workflow engineering · software integrity and verification · evidence/provenance systems · applied research · creative technology.

**Business inquiries:** [LilTundraOfficial@proton.me](mailto:LilTundraOfficial@proton.me)  
**Portfolio:** [Projects and maturity overview](PORTFOLIO.md) · [Project status and evidence matrix](PROJECT_STATUS.md) · [Commercial engagement](COMMERCIAL_ENGAGEMENT.md)

---

# Axelton Lab

**Human-directed AI workflow engineering and applied technology concepts.**  
**Founder-originated portfolio:** Eric Wesley Axelton  
**Business umbrella:** Get-It, Got It, Gone! LLC (GIGG LLC)

Axelton Lab is a development workspace for bounded, reviewable AI workflows. It is also the technical anchor for a broader portfolio spanning agent systems, evidence and provenance, creative technology, and applied research.

- [Founder profile and professional overview](PROFILE.md)
- [Explore the GIGG LLC portfolio](PORTFOLIO.md)
- [Project status and evidence matrix](PROJECT_STATUS.md)
- [Commercial licensing and partnership inquiries](COMMERCIAL_ENGAGEMENT.md)

> The portfolio is founder-originated and organized under the GIGG LLC business umbrella. Legal ownership and permissions are confirmed asset by asset; existing licenses and third-party rights remain in force.

## Project status

**Status:** Early scaffold / development prototype  
**Production readiness:** Not established  
**Target runtime:** Python 3.11+  
**Verification:** Independent execution-verification engine is proposed on [draft PR #5](https://github.com/Axel-ton/Axelton-Lab/pull/5). Its configured GitHub Actions workflow passed for commit `7e75eb28af64eb427389820f33d11d8d9e2a00ea`; the feature is not merged into the default branch.

## What it is designed to do

- Break a larger goal into bounded micro-actions.
- Keep task state and outputs traceable.
- Separate intent interpretation, planning, permission checks, and execution.
- Support modular domain capabilities and provider integrations.
- Preserve human approval for consequential actions.

These are design goals. Individual capabilities should be considered implemented only when their code and tests demonstrate them.

## Repository structure

- `core/` — task and workflow primitives.
- `copilot/` — intent and micro-action logic.
- `modules/` — domain-specific capabilities.
- `integrations/` — external-service boundaries.
- `data/` — data structures and storage interfaces.
- `security/` — permission and audit controls.
- `tests/` — unit tests.
- `docs/` — architecture and security baseline.
- `scripts/` — developer utilities.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

On Windows PowerShell, activate with:

```powershell
.venv\Scripts\Activate.ps1
```

Review configuration and scripts before execution. No production database, AI provider, or external account integration is assumed by this quick start.

## Safety model

- Human approval is required before consequential external actions.
- Integrations should receive least-privilege credentials.
- Secrets and personal/customer data must not be committed.
- Task proposals, approvals, execution results, and failures should be auditable.
- A passing unit test suite is not a security certification.

See [Architecture](docs/architecture.md) and [Security Baseline](docs/security-baseline.md).

## Development roadmap

1. Verify package installation and current test baseline (1–2 days).
2. Complete typed task contracts and deterministic lifecycle behavior (3–5 days).
3. Add bounded execution adapters and structured audit events (1–2 weeks).
4. Add failure, retry, timeout, permission-denial, and recovery tests (1 week).
5. Perform integration and security review before any production claim (separate milestone).

**Provisional functional prototype estimate:** 3–5 weeks, assuming the existing scaffold is stable and scope remains limited. This is not a production deployment commitment.

## Licensing

This repository uses a split-license arrangement. See [LICENSES.md](LICENSES.md) for the file-level scope. Do not assume the entire repository is covered by a single license.
