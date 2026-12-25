# Cross-Domain Learning and Cost Reduction

## Purpose

Reuse concepts and methods across research projects without merging their histories or assuming that a keyword match proves applicability. The initial implementation is deterministic, local, and provider-neutral.

## Retrieval behavior

- A mission can declare a small set of required concept IDs.
- The concept index normalizes words and aliases without an embedding model or external service.
- The default retrieval threshold is two distinct concept matches.
- Matching stops once the threshold is reached. Remaining concepts are reported as **not checked**, not falsely labeled missing.
- Meeting the threshold permits retrieval of a candidate only. It does not establish method quality, safety, or execution authority.
- The reported coverage floor is not a confidence probability.

## Cross-project knowledge links

Every link retains source project, target project, concept endpoints, relationship type, evidence references, and validation status. Proposed links can help discovery. Only evidence-backed, validated method-transfer links appear in the validated transfer query. Project histories remain separate.

## Method transfer and confidence

A reusable method records its source project, concept requirements, steps, required context, evidence references, validation state, and verified-success count.

The transfer assessment:
1. checks concept overlap;
2. identifies missing concepts and context;
3. computes a transparent heuristic confidence score from concept coverage, evidence status, context coverage, and prior verified successes;
4. allows a low-confidence candidate to be proposed when the retrieval threshold is met;
5. never authorizes execution.

The score is a prioritization signal, not a calibrated probability. Rejected methods cannot be proposed. Missing context remains visible for investigation. Execution authorization belongs to a separate policy and action layer.

## Repeat-cost learning

Cost observations retain:
- mission family, method identity, and context fingerprint;
- predicted and actual recurring-run resource vectors;
- separate discovery and setup costs;
- whether the outcome was independently verified;
- observation identity and timestamp.

Only verified runs with the same mission family, method, and context fingerprint contribute to repeat-run comparisons. Failed or unverified runs remain in the ledger but do not count as successful savings. Time, energy, compute, and money remain separate dimensions; the system never adds unlike units into an arbitrary total.

The summary reports first, latest, and average verified recurring cost, plus first-to-latest resource differences. Discovery and setup costs remain separate so one-time work is not charged again on every repetition.

## Integrated retrieval flow

`ResearchConvergenceEngine` connects the concept index, cross-project link index, and reusable-method evaluator. For each stored method, it stops concept matching when the configured threshold is met, preserves unchecked concepts as unchecked, retrieves related project links, and produces a transfer assessment. Candidates are ranked by the heuristic confidence signal; a low score does not suppress retrieval. The engine returns proposals only and has no execution interface.

The butter-to-rice example is a test fixture: a method learned in a butter-storage research context can be retrieved for rice in a pantry because the shared concepts (object and location) match. Storage-specific context is still evaluated separately.

## Current limits

- Matching is exact normalized alias matching, not semantic search.
- No live research provider, LLM, model training, tool execution, or autonomous code modification is connected.
- JSONL cost storage is intended for a single writer; concurrent-write locking, access control, and tamper-evident anchoring are not implemented.
- Resource values require a declared measurement convention from the caller. Example energy units are not physical measurements by themselves.
- Cost comparisons are meaningful only when context fingerprints and outcome criteria are comparable.
