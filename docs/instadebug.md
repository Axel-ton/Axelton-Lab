# InstaDebug — shared accountability and diagnostics

**Status: MVP contract and in-memory prototype. Not production-ready.**

InstaDebug is the shared diagnostic intake for Axelton Lab modules. Participating
services report structured events through a stable interface; they do not depend
on InstaDebug being available to continue their primary work. Diagnostic failure
must fail open and must never grant repair authority.

## Initial contract

- Every event identifies its reporting service, severity, UTC wall-clock time,
  monotonic timestamp, unique event ID, and optional correlation/evidence refs.
- The intake is thread-safe and bounded in memory.
- Health is derived only from the latest reported event. It is not proof that a
  process is alive or reachable; a missing event yields UNKNOWN.
- ERROR and CRITICAL mark the latest observed state as FAILING. A later INFO or
  WARNING changes it to OBSERVED; this is not an independently verified recovery.
- No automatic remediation, packet capture, network probing, persistent storage,
  secret collection, or AI-generated authoritative lessons are implemented.

## Required integration behavior

1. A module must continue its primary operation if diagnostic reporting fails.
2. Report errors with stable service names and correlation IDs where available.
3. Do not include credentials, tokens, private payloads, or personal data in messages.
4. Preserve source evidence separately before volatile buffers are cleared.
5. Repairs require explicit authorization and independent post-repair checks.

## Next gates

1. Add a no-throw adapter for optional reporting in application code.
2. Add persistent, append-only evidence storage with integrity verification.
3. Add heartbeat leases and stale-service detection (not just last-event state).
4. Add cross-service correlation and redaction tests.
5. Add isolated remediation proposals and an independent verifier.
6. Verify offline behavior, bounded resource use, and failure isolation before release.

The prototype is deliberately narrow: it establishes a contract without pretending
that telemetry collection, detective analysis, or autonomous repair already exists.
