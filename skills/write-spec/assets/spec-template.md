---
date: YYYY-MM-DD
author: <agent>
topic: topic-slug
stage: spec
status: draft
source: conversation
risk_profile: routine
readiness: draft
---

# Topic Title Spec

Optional scaffold: keep, rename, combine, or omit sections to serve the work.
Replace placeholders; prose, examples, tables, and commands are all valid ways
to express acceptance. Use the high-risk addendum where its concerns apply.

## Problem

Who is affected, what they do today, and why this matters now.

## Contract

When this ships, *[observable behavior]* holds, verified by `command-or-check`.

State the observable end-state and how to establish it with a command, example,
or manual check. Keep acceptance distinguishable from a proposed implementation;
include implementation context when useful. Pin a meaningful magnitude, floor, or
rate when mere existence, positive sign, non-emptiness, or completion could pass.

## Success Criteria

- Concrete behavior visible when it works.
- Another observable, checkable behavior.

## Evaluation

How the contract is measured.

For behavior-preserving work, define the reference behavior on ties, duplicates,
empty inputs, and other result-deciding edges; probe structural assumptions
against representative real data; include those edges in differential fixtures.

If this is a measurable product/experiment bet, set thresholds:
- Kill: signal that says stop.
- Scale: signal that says invest more.
- Graduate: signal that says it is done / promote it.

Omit the thresholds for mechanical or system specs.

## Scope

### In Scope

- Outcomes included in this contract (name results, not files).

### Out of Scope

- Outcomes explicitly excluded.

## Assumptions And Constraints

- Assumptions that shape the target.
- Constraints (technical, schedule, dependency, policy).
- For irreducible future uncertainty that does not change this contract: state
  its observable signal and containment expectation.

## Open Questions

- Unresolved decision, its consequence, and the action it blocks.

Drafts and unrelated investigation may continue while decisions remain open.
Before declaring readiness, resolve material blockers; describe any remaining
uncertainty and its containment. No literal completion marker is required.

Before readiness or dependent execution, complete a fresh independent agent
review, resolve material blockers, and have the reviewer verify substantive
fixes. Unrelated investigation and drafting can continue. Material revisions,
including changes to acceptance or proof, call for another fresh review; trivial
editorial updates do not. Keep a concise result or link when useful.

## Handoff

Optional: omit this section if there is no useful handoff. Otherwise state the
actual next action, consumer, or execution context, reusing existing authority.
No numbered menu or additional workflow is required.
