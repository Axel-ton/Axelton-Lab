# InfomercialBot ↔ Axelton Lab Integration Map

**Status:** Proposed integration design; no runtime integration has been enabled yet.  
**Source engine:** `Axpyric/infomercialbot`  
**Source revision reviewed:** `0255f0965bf5edac3690385a5d6afc2f5e604ae4`  
**Target scaffold:** `Axel-ton/Axelton-Lab`, branch `main` at review time  
**Decision:** Preserve both repositories. Integrate the builder as a separately versioned engine behind an Axelton Lab adapter. Do not bulk-copy the source tree or merge the two projects.

## 1. Executive decision

Use InfomercialBot's existing `autonomous_builder` package as the starting build/inspection engine, while Axelton Lab remains the user-facing copilot and authority boundary.

- **Axelton Lab owns:** assignment intake, user intent, delegated parameters, cross-domain routing, approval/authority policy, task identity, user-facing status, and final reporting.
- **InfomercialBot owns:** workspace inspection, build planning, dependency analysis, code-generation helpers, build/test execution, packaging, and builder-specific diagnostics.
- **Knowledge repository (to be added):** reusable findings, workflow variants, breakpoint records, failed approaches, improvement opportunities, and self-construction records. It must be a distinct, versioned capability—not an accidental side effect of builder logs.
- **Adapter owns:** translation between the two systems' task/result contracts. It must not create a second task manager, permission authority, or persistent memory authority.

The original InfomercialBot repository remains the source of truth for its engine. Axelton Lab consumes a pinned release or immutable source revision. Changes are developed and tested in the source repository first, then adopted by updating the pin.

## 2. Component disposition

### Reuse through the adapter (retain source ownership)

| InfomercialBot component | Current role | Integration disposition |
|---|---|---|
| `autonomous_builder/core/planner.py` | Creates a five-step plan | Reuse as a builder planning primitive after plan/execution semantics are corrected. |
| `autonomous_builder/core/task_manager.py` | In-memory task dependency/status tracking | Reuse only inside a builder run if needed; Axelton Lab remains authoritative for the delegated assignment. |
| `autonomous_builder/core/state_manager.py` | Saves latest plan/report/archive snapshot | Retain for builder-local state initially; not a substitute for assignment history or knowledge memory. |
| `autonomous_builder/intelligence/repository_analyzer.py` | Workspace inventory | Reuse. Add ignore rules, symlink policy, and bounded traversal tests before broad use. |
| `autonomous_builder/intelligence/dependency_analyzer.py` | Static import classification | Reuse as an advisory analyzer; test dynamic imports, namespace packages, and false classifications. |
| `autonomous_builder/intelligence/error_analyzer.py` | Classifies selected test failures | Reuse as diagnostic input only; a suggested fix is not a verified repair. |
| `autonomous_builder/verification/build_validator.py` | Workspace validation | Reuse after contract and edge-case tests. |
| `autonomous_builder/verification/test_runner.py` | Runs project tests | Reuse only inside an isolated execution boundary; current subprocess execution is not a sandbox. |
| `autonomous_builder/verification/report_generator.py` | Writes build report | Reuse as a builder report producer; normalize results into the Axelton Lab result contract. |
| `autonomous_builder/packaging/archive_builder.py` | ZIP and checksum packaging | Reuse after archive path, exclusion, symlink, and reproducibility tests. |

### Adapt before integration

| InfomercialBot component | Required change before use |
|---|---|
| `autonomous_builder/core/orchestrator.py` | Make the plan executable through task dependencies; capture and act on diagnoses; stop treating a test rerun as a repair; persist each step and recovery checkpoint; return structured results. |
| `autonomous_builder/execution/command_runner.py` | Replace executable-name-only trust with a restricted execution profile. An allowlisted `python` or `pytest` can still execute arbitrary project code. Add time/resource limits, environment filtering, process isolation, and explicit workspace policy. |
| `autonomous_builder/execution/permissions.py` | Do not treat caller-supplied operation labels as authoritative. Receive a validated capability grant from the host adapter and enforce operation/resource scope at the execution boundary. |
| `autonomous_builder/execution/executor.py` | Accept a structured, policy-checked operation; record the resolved workspace, command identity, capability grant, outcome, and artifact references. |
| `autonomous_builder/execution/workspace.py` | Retain path containment checks; add symlink/race and filesystem mutation tests. |
| `autonomous_builder/intelligence/code_generator.py` | Make writes transactional; persist rollback material safely; record content hashes and before/after state; add recovery across process restarts. |
| `config/settings.py` | Separate builder configuration from host authority. Do not allow environment flags alone to grant sensitive capabilities in a connected deployment. |
| `autonomous_builder/integrations/github_adapter.py` | Keep disabled until a separate GitHub scope model and tested implementation exist. Current `push_ref` intentionally refuses live pushes. |

### Build as new InfomercialBot capabilities

These are not present as complete capabilities in the reviewed source:

- Delegated assignment contract and scope-aware continuation.
- Durable workflow journal, checkpoints, idempotency, and resume.
- Problem-solving loop: investigate → diagnose → compare solution paths → select within delegated bounds → act → verify → recover.
- Workflow deviation records that preserve the original objective and explain why the route changed.
- Improvement Opportunity Register for useful discoveries that should not expand the current assignment.
- Read/write knowledge repository with retrieval for later jobs.
- Breakpoint/failure taxonomy and cross-domain tags.
- Knowledge lifecycle: observed, hypothesis, tested, validated, deprecated.
- Self-construction ledger linking requirements, design decisions, source changes, tests, releases, and known limitations.
- Specialized capability adapters (security, reliability, QA, media, music, metadata) that consume shared contracts without duplicating core services.

## 3. Axelton Lab ownership map

| Axelton Lab path | Authoritative responsibility | Integration rule |
|---|---|---|
| `core/task_manager.py` | User assignment identity and lifecycle | One authoritative task record per assignment. Do not mirror it as a second top-level task. |
| `core/orchestrator.py` | Host-level delegation and routing | Dispatch to InfomercialBot through an adapter; own continuation and user-visible status. |
| `core/context_manager.py` | Scoped context assembly | Supply only task-relevant context references; never implicitly load unrelated project or private data. |
| `data/storage.py` / `data/schemas.py` | Host records and storage contract | Store assignment/result references and provenance; do not duplicate the engine's internal state format. |
| `security/permissions.py` | Host policy decision | This is the policy authority. Engine policy is defense-in-depth, not a second source of truth. |
| `security/audit.py` | Host audit event contract | Record delegation, capability grants, adapter calls, results, deviations, and escalations. |
| `integrations/` | External and engine adapters | Add a narrow `infomercialbot_adapter.py`; keep imports optional/lazy until the engine dependency is installed. |
| `docs/` | Architecture and operating rules | Maintain this integration decision and update it when evidence changes. |

**Important host hardening item:** the current scaffold's `TaskRecord.approve(approver: str)` accepts a caller-provided identity string, and `require_human_approval(approved: bool)` accepts a Boolean. Neither proves an authenticated human identity or binds approval to an immutable action payload. Before consequential external actions are connected, replace these with an authenticated, action-bound, expiring approval record. Routine work already inside a delegated scope should not trigger repeated approval prompts.

## 4. Adapter contract

Create `integrations/infomercialbot_adapter.py` in a later implementation change. The adapter should translate a host assignment into a narrow engine request and return a normalized result.

### Input: `DelegatedAssignment`

Required fields:

- `assignment_id`: stable Axelton Lab task identifier.
- `objective`: intended outcome, not merely a list of implementation steps.
- `constraints`: explicit boundaries and exclusions.
- `workspace_ref`: approved workspace identifier; do not accept arbitrary filesystem paths from untrusted model output.
- `capabilities`: scoped operations granted by the host.
- `context_refs`: explicit references to relevant context/knowledge.
- `completion_criteria`: verifiable definition of done.
- `idempotency_key`: prevents duplicate execution after retries/resume.

### Output: `ExecutionResult`

Required fields:

- `assignment_id`, `engine_revision`, `run_id`, `status`.
- `original_plan` and `executed_path`.
- `completed_steps`, `failed_steps`, and `skipped_steps`.
- `diagnoses`, `decisions`, and rationale.
- `deviations` with original path, revised path, reason, scope check, and verification.
- `artifacts` with paths/URIs and SHA-256 where applicable.
- `test_results`, `evidence_refs`, and `known_limitations`.
- `next_actions` and a concise completion summary.

The adapter must preserve the original instruction verbatim or by immutable reference. It must not ask the user to repeat information already captured. If a step is blocked, preserve completed work, record the exact blocker, continue independent authorized steps, and resume from the last verified checkpoint when possible.

## 5. Knowledge repository contract

Start with human-readable Markdown records plus validated YAML/JSON metadata. Add semantic/vector retrieval only when corpus size and retrieval tests justify it.

Suggested structure in the InfomercialBot source repository:

```text
knowledge/
  README.md
  discoveries/
  problem-solutions/
  workflow-patterns/
  failed-approaches/
  improvement-opportunities/
  breakpoints/
  construction/
  indexes/
  schemas/
```

Every record should include:

- Stable finding ID and schema version.
- Source assignment/run and source revision.
- Created/updated timestamps and author/agent identity.
- Domain, component, workflow stage, and controlled tags.
- Evidence references and content hashes where applicable.
- Classification: observed, hypothesis, tested, validated, deprecated.
- Confidence, applicability, limitations, and review history.
- Related findings and superseding records.

Breakpoint tag dimensions should include stage, component, failure mode, trigger, dependency/trust boundary, impact, detectability, severity, confidence, and mitigation/recovery status. Use a controlled base taxonomy with namespaced extension tags. A workflow failure is not automatically a security incident; security findings require separate defensive validation.

Knowledge is retrieval-based learning, not automatic model-weight training. Retrieved notes must be surfaced with provenance and applicability; unverified notes must never silently become established facts. Keep secrets and assignment-private data out of shared knowledge unless explicitly permitted.

## 6. Integration topology and versioning

Preferred initial topology:

1. Keep `Axpyric/infomercialbot` as the engine source repository.
2. Keep `Axel-ton/Axelton-Lab` as the host/copilot repository.
3. Publish InfomercialBot as a versioned Python package when its public API is stable.
4. Until then, consume an immutable Git revision through an optional dependency/extra; never track a floating `main` branch in production.
5. Keep the adapter in Axelton Lab. Do not copy the engine source into Axelton Lab.
6. Add contract tests in Axelton Lab using a fake engine, plus integration tests against the pinned engine revision.
7. Promote an engine revision only after its own tests and host contract tests pass.

A Git submodule is not the first choice: it adds checkout/update friction and does not solve Python API compatibility. Reconsider it only if source-level co-development or reproducible vendored builds become necessary. Do not add a dependency pin until the engine package and API contract are tested.

## 7. Migration phases and acceptance gates

### Phase 0 — Baseline and contracts
- Freeze the reviewed source revision in this document.
- Run and record the InfomercialBot test suite in a controlled environment.
- Run the Axelton Lab test suite.
- Define adapter input/output schemas and ownership boundaries.

**Gate:** both repositories have reproducible baseline results; no code is copied or imported yet.

### Phase 1 — Adapter proof
- Implement a fake-engine adapter test in Axelton Lab.
- Map assignment ID, objective, constraints, context refs, status, result, and evidence.
- Prove no duplicate top-level task manager or permission authority is created.

**Gate:** host contract tests pass without requiring a live engine.

### Phase 2 — Read-only engine integration
- Pin the InfomercialBot package at an immutable revision.
- Use repository inspection, dependency analysis, planning, and report generation only.
- Do not enable code generation, command execution, GitHub writes, or network operations.

**Gate:** import compatibility, version pin, structured outputs, and tests pass.

### Phase 3 — Controlled local execution
- Add a sandboxed execution backend and task-bound capability grants.
- Make plan steps executable and persist checkpoints.
- Connect diagnosis to repair proposals and verified repair execution.
- Test interruption, resume, duplicate requests, rollback, timeouts, and partial failures.

**Gate:** no command runs outside its assigned workspace/capability; recovery is deterministic.

### Phase 4 — Knowledge and adaptive workflow
- Add deviation records, opportunity register, breakpoint schema, and knowledge retrieval/write.
- Separate facts, hypotheses, tests, and validated practices.
- Add deduplication, supersession, access control, and cross-job context tests.

**Gate:** retrieved knowledge carries provenance and cannot silently override the current assignment's constraints.

### Phase 5 — Self-documentation and specialized adapters
- Generate construction records from actual commits, configuration, tests, and release artifacts.
- Add specialized modules through adapters (security, reliability, QA, music/media/metadata).
- Keep each module scoped and independently testable.

**Gate:** the system can explain its own verified construction and limitations using source evidence, not generated claims alone.

## 8. Immediate blockers and known risks

1. **Plan/execution gap:** planner emits a task plan, but `Orchestrator.run_build()` does not execute that task list through `TaskManager`. It inspects, validates, tests, reports, and optionally packages the existing workspace.
2. **No actual repair loop:** `ErrorAnalyzer.analyze()` is called, but its diagnosis is discarded; the loop only reruns tests. `repair_attempts_used` is a retry count, not proof of repair.
3. **No durable task journal:** `TaskManager` is in-memory; `StateManager` writes one JSON snapshot directly and does not maintain an append-only event history or atomic checkpoint protocol.
4. **Execution is not sandboxed:** `CommandRunner` checks executable basename, but allowing Python/pytest allows arbitrary project code to run. `shell=False` prevents shell interpolation; it does not sandbox the process.
5. **Operation classification is caller-controlled:** the executor applies policy only for selected `operation_kind` values. A caller can mislabel a consequential command as a local command unless the boundary is redesigned around capability grants.
6. **Generator rollback is process-local:** previous file contents are held in memory; rollback is not durable across process restart and writes are not transactional.
7. **GitHub adapter is a stub:** `push_ref()` checks policy then intentionally raises because live push is offline/unimplemented.
8. **Test runner fallback mismatch:** pytest-style tests are not executed by the unittest fallback; the README documents this limitation.
9. **Host approval model needs hardening:** approval must be authenticated and bound to the exact action/scope; routine delegated work should proceed without redundant prompts inside that scope.
10. **Licensing/provenance:** both repositories declare MIT, but retain source attribution and notices when consuming or redistributing engine code. Reconfirm license and third-party notices before packaging a combined distribution.

## 9. Non-goals for this integration

- Do not merge all InfomercialBot code into Axelton Lab.
- Do not replace Axelton Lab's task identity, context boundary, or host permission authority.
- Do not make the builder's current command runner a production sandbox.
- Do not enable autonomous public publishing, payment, account changes, destructive operations, or remote Git pushes.
- Do not treat every operational breakpoint as a vulnerability.
- Do not automatically import HAKUMADI, Ghost Protocol, Horizon Protocol, LOSScents, private datasets, signing keys, or unrelated proprietary architecture.
- Do not claim self-awareness or model training from documentation retrieval.

## 10. First implementation task

After this map is reviewed, the first code change should be a small adapter contract and fake-engine contract tests in Axelton Lab. In parallel, repair the planner/orchestrator execution gap in the InfomercialBot repository. Only after both sides pass should the pinned engine be enabled in read-only mode.

**Success condition:** one human assignment enters Axelton Lab, is delegated once to the pinned InfomercialBot engine, returns one traceable result, and leaves both systems' ownership boundaries intact.
