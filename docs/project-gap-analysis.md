# Project Gap Analysis

## Purpose

The project-recovery module compares a declared deliverable manifest with an observed file inventory. It reports what is present, what is missing, what may be recovered from cited sources, what may be reconstructed from cited specifications, and what remains unresolved.

## Safety boundary

- Analysis is read-only and accepts paths supplied by the caller.
- It does not scan the filesystem, create or modify files, execute project code, fetch remote sources, or restore secrets.
- A recovery reference is evidence that a source may exist; it is not proof that recovery succeeded.
- A specification reference supports a reconstruction plan; it does not prove the reconstructed artifact is historically identical to the missing original.
- Missing credentials, private keys, original datasets, and other authenticity-bearing materials remain unresolved unless the original material is recovered through an authorized process.
- Missing dependencies are reported as blockers.
- Any subsequent file creation or consequential action must be a separately approved workflow.

## Classification

| Status | Meaning |
|---|---|
| present | Exact relative path exists in the observed inventory. |
| recoverable | A recovery source reference was supplied. |
| reconstructable | A specification reference was supplied. |
| unresolved | No recovery source or specification was supplied. |
| optional_missing | A non-required artifact is absent. |

## Example

~~~python
from modules.project_recovery import ArtifactRequirement, analyze_project_gaps

requirements = [
    ArtifactRequirement("README.md"),
    ArtifactRequirement(
        "src/adapter.py",
        specification_refs=("docs/adapter-contract.md",),
    ),
    ArtifactRequirement("secrets/signing-key.pem"),
]

report = analyze_project_gaps(requirements, observed_paths=["README.md"])

for item in report.items:
    print(item.path, item.status.value, item.action.value, item.blocked_by)
~~~

The signing key is reported as unresolved. The module never fabricates it.

## Relationship to GLITCH-OPS

This is a generic planning capability that a separate GLITCH-OPS adapter could call in the future. It does not import, replace, or modify GLITCH-OPS. GLITCH-OPS remains responsible for its own intake and sorting behavior.

## Relationship to HAKUMADI

No HAKUMADI dependency or private provenance implementation is included. A future integration must use a separately reviewed, provider-neutral interface and must not move private-core code or data into this public scaffold.
