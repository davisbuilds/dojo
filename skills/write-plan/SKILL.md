---
name: write-plan
description: 'Sequence a settled target into a grounded execution plan. Use when dependencies, rollout ordering, or verification gates need explicit planning, or a reusable implementation plan is requested. Accept clear tickets, conversations, and existing contracts; multiple files alone do not require a plan or a new spec.'
skill-type: workflow
version: 4.0.0
---

# Write Plan

Sequence work when dependencies, rollout, or handoff need explicit coordination.
A useful plan records grounded steps and proof of the accepted outcome. Its
acceptance gate is that outcome, not compliance with the proposed mechanism.

## When To Use

- The user requests an implementation plan or a reusable execution handoff.
- Dependencies, rollout ordering, or verification gates need explicit planning.

An ordinary multi-file change with clear requirements and execution order does
not require a saved plan. Consult only the relevant guidance and continue the
authorized work. A clear ticket or conversation can supply the target; no
separate `write-spec` artifact is required when that target is sufficient.

## Boundaries

Follow the user's scope and existing authority. Planning-only requests do not
authorize implementation; an implementation request does not need another
approval just because a plan was useful along the way.

Resolve decisions that change scope, acceptance, or safety before prescribing
dependent work. Consult `write-spec` for that concern when useful; do not demand
a new document merely because the work is non-trivial or coupled. Consult
siblings without inheriting their full workflows, artifacts, or handoffs, while
following higher-priority harness loading rules.

## Workflow

### Ground the target and seam

Reuse the accepted contract and evidence, linking a spec when one exists. Read
the exact source being changed and trace the relevant data/call path before
prescribing a mechanism. Find the smallest seam that satisfies the target.
For a defect class or cross-cutting property, inspect sibling/alternate paths
that could violate it; cover them or state their scope explicitly.

Resolve facts available now. Keep irreducible future uncertainty in the risks
with its signal and mitigation. For an external tool assumption that the plan
depends on, use an observed command/result rather than an unrelated repo citation.
Date runtime evidence and identify the build and entry point; recheck it when
relevant code, configuration, or runtime inputs change.

### Sequence work and proof

Group tasks by meaningful, independently verifiable behavior and actual
dependencies. Avoid invented time quotas or tiny steps that add no coordination
value. Each task should name the relevant files, intended change, acceptance,
and proof as applicable; reuse shared evidence rather than repeating its full
description.

Plan checks at the seam that establishes the outcome. Include relevant failure,
compatibility, and recovery cases. For changed tests, establish runner discovery
and a command that runs the literal test path or selector; mark future execution
as planned, not observed. A green suite on each side of an interface does not
prove their integration.

Use `references/seam-selection.md` for detailed grounding, evidence-fidelity,
and non-degenerate acceptance examples when those concerns apply.

## Output

For consultation, use the task's existing plan or concise execution notes. Write
a durable plan when requested, project-required, or useful for coordination and
later execution. Use the metadata convention below for saved plans. Do not
produce duplicate spec/plan artifacts solely to satisfy sibling routing.

<!-- INCLUDE: risk-profile-gate -->
<!-- AUTO-GENERATED from skills/_fragments/risk-profile-gate.md — do not edit -->
## Risk Profile

For a new artifact, record `risk_profile: routine|high` and
`readiness: draft|ready` separately from delivery `status`.

- `routine` is the default.
- `high` applies when authority, sensitive data, irreversible effects, migration,
  or agreement across retries and partial failures makes a plausible mistake
  consequential. Judge the actual boundary and consequence, not a keyword or
  the number of files.

Legacy artifacts without these fields remain routine/draft. Reclassify when
source or runtime evidence changes the risk. For high-risk work, consult the
relevant parts of this skill's risk reference; its addendum is optional. The
classification selects review concerns, not a mandatory document layout.
<!-- /INCLUDE: risk-profile-gate -->

This classification applies to a plan artifact; it does not require one for
every multi-file task. Preserve authority, privacy, migration/recovery, and behavioral verification
requirements during consultation too. Do not skip an unresolved safety decision
or downgrade risk to bypass unresolved concerns.

## Saved Plans

Use `assets/plan-template.md` as an optional starting point at
`docs/plans/YYYY-MM-DD-<topic>-plan.md`, or update the existing plan. Rename,
combine, or omit sections and task fields to serve the work. A short sequence
with clear dependencies and proof can be sufficient; a matrix is optional.

Keep `date`, `topic`, `stage: plan`, and delivery `status` in frontmatter. New
artifacts also name the producing agent in `author` and record `risk_profile`
and `readiness`. `source` is optional provenance. Legacy documents without
risk/readiness remain routine/draft and need no invented attribution.

Make the accepted outcome, grounded changes, actual dependencies, and evidence
needed to finish understandable. Record shared observations once and link them
where useful. Distinguish observed behavior from assumptions and future checks.
File references, numbered tasks, and criterion IDs are optional coordination
tools; keep declarations and references consistent when using them. Preserve
existing cited IDs. A handoff is useful only for a real transfer of work.

For `high`, consult `references/high-risk-readiness.md` for relevant authority,
recovery, compatibility, and evidence concerns. Its addendum offers optional
prompts. Reuse a sufficient accepted contract; a separate spec is not required.
An explicit repository-relative `spec:` link must resolve safely. A high-risk
plan may reference a draft spec while both develop; before that plan is marked
ready, its linked spec must also be high-risk and ready. A missing decision
blocks the dependent action, not unrelated investigation or drafting.

## Verification And Review

For a saved plan, run:

```bash
python3 <skill-dir>/scripts/validate_plan.py docs/plans/<filename>.md
```

The validator resolves `spec:` and conventional file references from the plan's
Git root. Use `--repo-root <path>` for relocated artifacts; outside Git the
fallback is the caller's working directory. Fix metadata, path, and explicit
reference errors. Passing establishes mechanical consistency, not execution
readiness; missing sections and wording choices are not lint findings.

Review the actual plan against the accepted outcome and current source. Check
whether the steps are feasible, dependencies are ordered, important consumers
are covered, and verification can detect a plausible failure. Review relevant
partial-failure, authority, and recovery concerns without prescribing a fixed
set of sections. Each blocking finding names a concrete execution failure,
missing decision, or inadequate proof and its consequence.

After drafting a spec or plan, launch a fresh independent review agent. Give the
reviewer the artifact, accepted requirements, relevant source, and evidence in
fresh context, independent of the author's reasoning history. This applies to
routine and high-risk artifacts; scale review depth to the work.

Before readiness or dependent execution, complete the review, resolve material
blockers, and have the reviewer verify substantive fixes. Unrelated investigation
and drafting can continue while review is pending. After a material revision,
including changes to approach, scope, assumptions, risk, acceptance, or proof,
obtain another fresh independent review. Trivial editorial updates need no new
review. Reusing an already reviewed, unchanged artifact or consulting this skill
without drafting one does not start a new review cycle.

Set `readiness: ready` only after this review gate is satisfied. Preserve a
concise review result or reference where another consumer needs it. No fixed
critique labels or completion phrases are required. Review does not grant
operational approval or replace tests and runtime evidence.

Report the artifact and meaningful readiness limits. Continue authorized work;
a plan-only request ends with the plan.

## Resources

- `assets/plan-template.md` — saved plan scaffold.
- `references/seam-selection.md` — grounded seams, test discovery, and proof fidelity.
- `references/high-risk-readiness.md` and `assets/high-risk-plan-addendum.md` —
  risk-specific review guidance and optional prompts.
- `commands/workflows/plan.md` — explicit planning command wrapper.

## Sibling Skills

- `write-spec` — resolve a material gap in the accepted target.
- `brainstorming` — explore unsettled direction or alternatives.
- `deep-research` — gather missing external evidence.
- `first-principles` — resolve a consequential architectural choice.
