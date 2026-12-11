---
date: YYYY-MM-DD
author: <agent>
topic: topic-slug
stage: plan
status: draft
source: conversation
risk_profile: routine
readiness: draft
---

# Topic Title Plan

Optional scaffold: keep, rename, combine, or omit sections and task fields to
serve the work. Reuse shared observations and proof instead of repeating every
field per task. Use the high-risk addendum where its concerns apply.

## Goal

State the accepted outcome and link its contract or ticket when available. A
clear conversation can supply a sufficient target; a separate spec is optional.
Completion criteria trace to the accepted outcome. An explicitly linked spec
may remain draft while the plan develops; a ready high-risk plan requires its
linked spec to be high-risk and ready.

## Scope

### In Scope

- What is included in this implementation pass.

### Out of Scope

- What is explicitly excluded for this pass.

## Assumptions And Constraints

- Assumptions that shape the approach.
- Constraints (technical, schedule, dependency, policy).

## Map Before You Cut

For tasks touching existing or coupled code, trace the ground before prescribing:

- Data/call path the change rides on (who calls what, what state flows where).
- The thinnest seam that satisfies the contract.
- Every sibling, alternate, upstream/downstream, error, and ported path that must
  preserve the same property; give each a completion criterion or scope exclusion.
- Resolve current questions by reading/grepping before writing steps. A risk is
  an irreducible future uncertainty, not a lookup deferred to execution.
- Ground existing-code changes in the exact target file/symbol and observed
  behavior. Neighboring precedent supplies research context, not target
  verification. Record shared evidence here or link it from affected tasks;
  the example task fields below are optional.

Use this section for shared grounding; omit it when the task blocks already
contain the relevant evidence or the work is self-contained.

## Task Breakdown

### Task 1: Name

**Objective**

Describe the concrete outcome of this task.

**Files**

- Create: `path/to/new.file`
- Modify: `path/to/existing.file`
- Test: `tests/path/to/test.file`

**Dependencies**

Name actual dependencies, if any. Distinguish open decisions from work that
can proceed independently.

**Assumptions Verified**

- For existing-code changes: cite the exact target and observed behavior that
  supports this cut, or link shared grounding recorded above.
- For create-only work, omit this marker or label useful cross-file precedent as
  `Research Context`; do not invent a target-file citation.

**Implementation Steps**

1. Step with a concrete, grounded action.
2. Step with a concrete, grounded action.

**Verification**

- Run: `command`
- Expect: observable pass signal

**Test Discovery Verified**

Include only when this task creates or changes tests:

- Runner/discovery evidence: `package.json`, `pyproject.toml`, or equivalent
  includes the new test path.
- Name the command that runs the literal new test or exact selector. Distinguish
  observed discovery evidence from execution planned after the file exists.

**Done When**

- Acceptance criterion that traces to the contract's end-state and pins a
  meaningful magnitude, floor, rate, or non-degeneracy bound when needed.

## Risks And Mitigations

- Risk: irreducible future uncertainty (not a repository lookup that can be
  resolved now).
  Signal: how the uncertainty is observed.
  Mitigation: concrete prevention, containment, or fallback.

## Verification Matrix

| Requirement | Proof command | Expected signal |
| --- | --- | --- |
| Requirement description | `command` | Deterministic pass signal |

Before readiness or dependent execution, complete a fresh independent agent
review, resolve material blockers, and have the reviewer verify substantive
fixes. Unrelated investigation and drafting can continue. Material revisions,
including changes to acceptance or proof, call for another fresh review; trivial
editorial updates do not. Keep a concise result or link when useful.

## Handoff

Optional: omit this section if there is no useful handoff. Otherwise state the
actual next action, consumer, or execution context, reusing existing authority.
No numbered menu or additional workflow is required.
