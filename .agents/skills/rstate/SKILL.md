---
name: rstate
description: Inspect readiness, runs and Spec Kit coverage or generate an offline project review dashboard without changing workflow state.
argument-hint: "validate|summarize|resume-point <run.json> | specs <feature-id> | project | dashboard [--business] [--since <revision>]"
---

# Read-Only Execution State

For optional tips in user-facing chat only, follow `_rflow_shared/learning.md`.

For `rstate dashboard [--business] [--since <revision>]` follow
`_rflow_shared/portable.md`. Run the configured Python from the active project
root with `-B` and the absolute installed path to `scripts/dashboard.py`.
Pass only the requested options, treating the local revision as one literal
argument. With no revision the comparison uses HEAD. Never infer a review.
Return the generated HTML path and any warnings. Explain that the report is
a local snapshot, refreshed by rerunning the command. Business view hides
engineering details on screen only. Keep the complete file private.
Only the report under paths.reports may be refreshed. Do not start a server,
change state, approve work, install tools silently or upload the report. Stop.

For exactly `rstate project` in either mode use **Readiness status** in
`_rflow_shared/project_definition_contract.md`. Run the read-only
`project_definition.py status` procedure there, or its manual pure equivalent.
Check the underlying results and approval authority. Report separate targets,
assessments, approvals, deliverable and evidence gaps for each scope.
If no definition exists say so. Treat missing or stale evidence as unverified.
Never write or advance readiness. Stop before run or feature inspection.

For a managed library status or trace request use read-only inspect, compare or trace in `_rflow_shared/library_contract.md` and stop.

When configured, apply the relevant sections of `_rflow_shared/portable.md`.

For `rstate specs FEATURE` check features.specifications and run
`python -B .agents/skills/_rflow_shared/scripts/speckit.py status FEATURE`.
Report freshness, blockers, changed IDs and planned coverage by chunk,
criterion and check. Missing or stale inputs block staging. Planned coverage
never establishes execution success. Stop here for this read-only query.

Use `scripts/state_semantics.py` to validate `execution_run` or `batch_run`
state, summarize it, or identify its exact resume boundary. The projection is
bound to source path and SHA-256 and exposes only stable lifecycle, candidate,
active-role, resident-role identity/state, effective `strict_judge`, audit,
effective cohesive worker runtime, timing, cleanup, concurrency, compact child,
and blocker fields. Missing legacy `strict_judge`, `worker_model`, and
`worker_effort` fields project as `false`, `sol`, and `medium`.

Resume points distinguish already-published `ACCEPT`, `REPAIR_REQUIRED`,
`FULL_AUDIT_REQUIRED`, and `TERMINAL_FAIL` verdicts. A required full audit
reactivates the resident judge by default and selects a fresh replacement only
when effective `strict_judge=true`; an expired deadline selects terminal
publication instead of further dispatch.

Lead with phase, outcome, blockers and cleanup. For `resume-point` show the
validated next action and owner. Preserve the source digest in JSON.

Never write run state, continue execution, choose a transition, infer a verdict,
or turn cleanup evidence into acceptance.
