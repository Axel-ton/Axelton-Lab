# Independent Verification Engine

## Purpose

The verification layer evaluates a declarative execution record against explicit assertions and locally available evidence. It does **not** execute the action described by the record and does not assume that an agent's success claim is true.

## Status semantics

| Status | Meaning |
|---|---|
| `VERIFIED` | Successful outcome, at least one assertion, all assertions pass, and every referenced evidence file exists and matches its SHA-256 digest. |
| `FAILED` | The record declares failure, an assertion fails, evidence is tampered with, or an unsafe evidence path is supplied. |
| `UNVERIFIED` | Evidence is missing/incomplete, the outcome is partial/unknown, or the record lacks enough information to establish success. |

A verified result establishes consistency between the record, assertions, and hashed files. It does not prove that the underlying real-world action was authorized, truthful, safe, or complete beyond the supplied checks.

## Record contract

The version-1 JSON contract is in [execution-record.schema.json](../schemas/execution-record.schema.json). Evidence paths are relative to the evidence root supplied to the CLI. Absolute paths, traversal paths, and resolved paths outside that root are rejected.

Example:

```json
{
  "schema_version": 1,
  "run_id": "run-001",
  "task_id": "task-001",
  "action": "generate-report",
  "outcome": "success",
  "assertions": [
    {"id": "report-created", "expected": true, "observed": true, "passed": true}
  ],
  "evidence": [
    {"path": "artifacts/report.txt", "sha256": "REPLACE_WITH_64_CHARACTER_SHA256"}
  ]
}
```

## Usage

```bash
python -m verification.cli execution-record.json --evidence-root ./run-output
```

Write a report to a file:

```bash
python -m verification.cli execution-record.json --evidence-root ./run-output --output verification-report.json
```

Exit codes: `0` verified, `2` unverified, `3` failed verification, `1` record/CLI error.

## Trust boundaries and limitations

- The record is untrusted input. Treat it as a claim, not as ground truth. Version 1 recomputes equality assertions (expected == observed) and rejects a producer-supplied passed flag that disagrees.
- SHA-256 detects mismatch against the supplied digest; it does not establish who created the file or when.
- A digest in the same untrusted record is not an independently trusted timestamp or signature.
- This initial implementation has no key management, signature verification, remote attestation, append-only storage, or execution sandbox.
- Do not place secrets or sensitive personal data in records or reports.
- Verification reads evidence files; it never runs commands, scripts, macros, or artifacts.
- The schema is published for interoperable producers; runtime checks enforce the core required fields and evidence rules without a third-party JSON Schema dependency.
