# Axelton Lab — Architecture

## Purpose
Axelton Lab is a human-directed AI copilot for cross-domain micro-action workflows, creativity, productivity, music production, metadata automation, and experimentation with model fine-tuning.

## Operating model
1. The human defines the goal, constraints, and permitted context.
2. The copilot parses intent and proposes bounded micro-actions.
3. The system records inputs, proposed actions, evidence references, status, and outputs.
4. The human reviews and approves consequential actions.
5. An explicitly configured adapter may execute only the approved operation.
6. Results and failures are recorded for later review.

AI may recommend, draft, organize, and prepare. It is not authority to publish, spend, delete, send, modify accounts, or cause consequential external effects without explicit human permission.

## Package boundaries
- core/: task lifecycle and orchestration primitives.
- copilot/: intent, micro-actions, recommendations, and feedback.
- modules/: isolated domain capabilities.
- integrations/: provider and external-service adapters.
- data/: schemas and storage contracts.
- security/: permission checks, secret-handling policy, and audit events.

## Distribution boundary
This repository is a public-facing scaffold for isolated, versioned components. Do not place private-core architecture, proprietary workflows, private datasets, signing keys, credentials, or unrelated project internals here. HAKUMADI and other private systems are not imported as dependencies or exposed by this skeleton.

## Traceability
Every task should retain its input summary, proposed action, approval record, evidence references, output summary, timestamps, and errors. Distinguish observed source data from generated recommendations and interpretations.

## Deferred decisions
No production database, AI vendor, fine-tuning pipeline, cloud runtime, or external account integration is selected by this scaffold. Those require separate threat, privacy, licensing, and operational review.
