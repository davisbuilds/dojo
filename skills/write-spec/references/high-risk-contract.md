# Reviewing High-Risk Contracts

Use the concerns that apply to the actual work. They guide review rather than
require headings, tables, a fixed scenario taxonomy, or a separate document.
Reuse an accepted contract and preserve the decisions and identifiers its
consumers already rely on.

## Outcomes Worth Making Explicit

- For an authority boundary, describe allowed and forbidden effects, including
  indirect paths and ambient credentials. Identify the authoritative identity
  or policy source and safe behavior when its answer is unknown.
- For durable or remote effects, describe the invariant across partial failure,
  retries, duplicates, concurrency, and recovery. State which outcomes a failed
  attempt may leave behind.
- For migrations and mixed versions, specify how legacy state is read, contained,
  or migrated, and what remains safe during partial rollout.
- For evidence-dependent decisions, identify what was measured, what the result
  establishes, and when the input or runtime changes invalidate it.

Choose failure scenarios that could disprove the relevant claims. An operation
that should succeed provides the control for an operation that must be refused.
A migration needs credible recovery evidence; unrelated scenario classes need
not be filled with invented examples or not-applicable boilerplate. Criterion
IDs are optional, but preserve definitions where other artifacts cite them.

## Readiness Review

Keep unresolved material decisions visible while drafting. Review the target
against source, actual consumer behavior, and the available evidence. A reviewer
should identify a concrete failure, missing decision, or inadequate proof behind
each blocking finding. Suggested organization or preferred vocabulary is not a
blocking defect.

Use independent critique for consequential or uncertain work when supported and
authorized. Check substantive revisions against the findings they address;
repeat the broader review when changed assumptions or consequences warrant it.
Do not require a fixed number of named critique rounds.

Before setting `readiness: ready`, resolve blockers affecting the contract and
its dependent actions. Preserve a concise result or reference to the review
where another consumer needs it. A marker saying complete is not evidence that
review happened; deterministic validation proves only the checks it implements.
Review cannot grant operational approval or replace tests and runtime proof.
