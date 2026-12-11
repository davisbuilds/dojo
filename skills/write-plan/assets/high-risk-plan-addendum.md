## High-Risk Readiness

Optional scaffold: use the sections, tables, or individual prompts that help
explain the actual risk. Rename, combine, or omit them; prose, diagrams, and
links to existing evidence are equally valid. No fixed scenario classes or task
numbers are required. Relevant risks still need resolution before dependent
actions.

### Traceability

Connect outcomes to work and proof. Use stable IDs and numbered tasks when
useful; preserve existing citations. Semantic coverage matters beyond ID presence.

| Contract ID | Task | Proof |
| --- | --- | --- |
| Criterion or scenario | Relevant work | Observable evidence |

### Capability And Authority Map

| Actor | Allowed | Forbidden | Effective-runtime proof |
| --- | --- | --- | --- |
| Actor | Allowed outcome | Forbidden outcome | `command` plus host observation |

### Side Effects And Failure Windows

| Effect | Before | After | Recovery |
| --- | --- | --- | --- |
| Effect | Observable state | Observable state | Recovery or reconciliation |

Cover the interruption points between effects. Calling a transition idempotent
does not establish how it recovers after a partial failure.

### Evidence Lifecycle

| Evidence | Trusted producer | Created | Claim | Consumers | Freshness |
| --- | --- | --- | --- | --- | --- |
| Artifact | Producer | Phase/task | Exact claim | Named consumers | Invalidation rule |

Distinguish pre-action intent from post-action receipts. Bind evidence to the
bytes actually consumed through capture, freezing, or revalidation when they
can change between measurement and use.

### Consumer Closure

- Map producers, duplicates, cadence, outcomes, supersession, retries,
  compatibility, and cleanup consumers; update atomically or state the safe
  transitional invariant.

### Lifecycle And Compatibility

- State behavior for legacy state, version skew, partial rollout, retry, and
  supersession.

### Execution Hooks

- Review dependency, startup, build, migration, and lifecycle hooks that may run
  before the intended guardrail.

### Capability Stop Gates

- When an unknown assumption blocks execution, plan a bounded runtime probe
  before its dependent action. Cover relevant allowed/forbidden behavior,
  indirect paths, ambient authority, state classes, and evidence invalidation.
- Use known-positive controls for refusal or measurement claims. Task 0 is one
  possible representation; drafting and independent investigation can continue.

### Readiness Review

- Mechanical checks and their result:
- Fresh independent review and linked findings:
- Material blockers and the evidence that resolves them:
- Reviewer verification of substantive fixes:

Adapt or omit these record fields; the review itself is required. Before
readiness or dependent execution, complete a fresh independent review, resolve
material blockers, and have the reviewer verify substantive fixes. Unrelated
investigation and drafting can continue. Material revisions, including changes
to acceptance or proof, call for another fresh review; trivial editorial updates
do not. Review does not grant operational approval or replace runtime verification.
