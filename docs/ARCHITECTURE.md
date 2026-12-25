# Axelton Lab — Initial Architecture

## Purpose

Axelton Lab is the project foundation for a human-AI co-pilot supporting cross-domain micro-action workflows, creative production, and metadata-driven automation.

## Design boundaries

- **Human authority:** the system proposes and organizes work; consequential actions require an explicit execution layer and policy.
- **Small actions:** workflows are decomposed into inspectable, ordered micro-actions.
- **Provenance:** hashes identify byte-level file content. A hash alone does not prove authorship, ownership, time of creation, or chain of custody.
- **Provider-neutral core:** model providers and external services belong behind adapters, not inside domain models.
- **No secret storage in source:** credentials must come from a future secret-management integration or runtime environment.
- **No implicit side effects:** the starter modules do not upload files, publish music, spend money, or execute shell commands.

## Current package map

- `models.py`: micro-action and workflow record data structures.
- `workflows.py`: workflow construction and validation.
- `provenance.py`: SHA-256 file hashing and JSON manifest primitive.
- `music.py`: descriptive track metadata and basic validation.
- `cli.py`: minimal command-line entrypoint.

## Planned extension points

1. Adapter interfaces for AI model providers and external platforms.
2. Persistent workflow/event storage with append-only audit history.
3. Human approval gates and policy checks for external actions.
4. Import/export pipelines for music and creative asset metadata.
5. Test fixtures and integration contracts for each connector.

These are roadmap items, not implemented capabilities.
