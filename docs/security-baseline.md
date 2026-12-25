# Security Baseline

- Least privilege: integrations request only scopes needed for one operation.
- Human control: consequential external effects require explicit, recorded approval.
- No secrets in Git: inject secrets at runtime or use a dedicated secret manager.
- Data minimization: load only context required for the stated task.
- Traceability: record actor, task, approval, outcome, timestamps, and evidence references.
- Safe defaults: adapters prepare operations before execution; no automatic publishing, payments, deletion, or account changes.
- Versioned distribution: release isolated components with provenance and integrity records.
- Privacy: do not commit personal, customer, or private creative datasets without documented rights and consent.
