# Constraint-Aware Intake, Scope Reconciliation, and Deadline Planning

## Purpose
Plan the requested outcome against inspected conditions. Do not assume every step in an initial estimate is necessary, and do not reuse an existing resource until condition, compatibility, and safety are affirmatively verified.

## Lifecycle
1. Preserve the requested outcome, constraints, and acceptance criteria.
2. Record existing resources and inspection evidence.
3. Record condition, compatibility, and safety verification independently.
4. Reconcile expected steps against the steps actually required.
5. Identify omitted, added, and unchanged work.
6. If scope, cost, or timing changes, prepare an approval request and customer notice.
7. Keep the request pending until an authorized human records a decision.
8. Compare Basic, Enhanced, and Maximum options against acceptance, quality, lifecycle, cost, risk, dependencies, exclusions, and upgrade path.
9. Estimate elapsed time from the dependency graph's critical path. Independent tasks may overlap; dependent tasks may not.
10. Verify the delivered outcome against the original acceptance criteria.

## Resource reuse rule
A resource is a reuse candidate only when its condition is good, compatibility is explicitly true, safety verification is complete, and at least one inspection evidence reference is recorded. Plan-tier acceptance, safety, and declared constraint claims also require supporting verification references. Unknown or incomplete inspection is not approval to reuse. A candidate still requires domain-specific acceptance checks.

## Deadline model
Each task has a minimum and maximum duration and explicit dependencies. The schedule estimate uses the longest dependency path rather than adding every task duration. This assumes independent tasks can run concurrently; if staffing, equipment, or access limits prevent that, model those limits as dependencies. Empty plans are unverified. A plan is:
- feasible when its conservative estimate fits the deadline;
- conditional when only its optimistic estimate fits;
- infeasible when even its optimistic estimate misses;
- unverified when acceptance or safety has not been verified.

Hard safety, legal, quality, and compliance constraints are not traded away to meet a deadline. The caller must explicitly list required hard and quality constraints, and each plan tier must list the matching verified constraints; missing verification produces an unverified assessment. A conditional estimate is not a delivery promise.

## Scope and approval boundary
A scope delta distinguishes omitted, added, and unchanged work. The notice generator produces text for human review; it does not send messages. Approval records are data structures, not authenticated approvals. Generating a notice does not authorize additional work or charges.

## Explicit limitations
- This increment does not inspect physical equipment; a person or trusted inspection integration must supply observations.
- It does not research external benchmarks or establish that duration estimates are empirically accurate.
- It does not execute or parallelize work; it estimates elapsed time from declared dependencies.
- It does not send customer notices or authenticate approval.
- ResourceVector monetary units are caller-defined minor currency units; currency and scale must be agreed outside this module.
- It does not replace professional, legal, safety, or regulatory review.
