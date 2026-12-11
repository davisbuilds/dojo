---
name: write-spec
description: 'Define what done means before building: observable outcomes, acceptance criteria, and how to verify them. Use when material target decisions remain unresolved or a durable specification is requested or needed for coordination. Reuse an accepted ticket, conversation, or contract when it already defines the target.'
skill-type: workflow
version: 4.0.0
---

# Write Spec

Define what must be true and how to check it. Use a durable specification when
it helps consumers agree on or retain that contract. Thinking through acceptance
does not by itself require publishing a spec file.

## When To Use

- Material scope, behavior, or acceptance decisions remain unresolved.
- The user requests a specification, or coordination needs a durable contract.

An accepted ticket, conversation, or existing document can already supply the
contract. If it is clear and sufficient, reuse it and continue the authorized
task. Neither multi-file work nor consulting this skill requires a new spec.

## Boundaries

Follow the requested scope. Specification-only work does not authorize code
changes. During an implementation request, resolve the missing decisions without
inheriting a document pipeline or additional permission checkpoints.

Consult relevant sibling sections without activating their whole workflows.
Escalate for an unresolved material decision or evidence gap, not domain overlap.
Follow higher-priority harness loading rules.

## Workflow

1. **Resolve current uncertainty.** Read relevant source, docs, and behavior.
   Ask the user only about choices that change the contract and cannot be
   inferred from existing intent. Separate blocking decisions from irreducible
   future uncertainty; record the latter's signal and containment. Use
   `references/uncertainty-triage.md` when that distinction is difficult.
2. **State the outcome and proof.** Tie acceptance to observable behavior and
   checks that can fail for the defect in question. Pin a meaningful floor or
   non-degenerate case when empty/trivial output could pass. An existing check
   can be reused; a second template does not add evidence.
3. **Check relevant failure modes.** Consider affected consumers, old or malformed
   inputs, permissions, partial failure, and recovery proportionately. For
   behavior-preserving work, define the reference behavior on ties, duplicates,
   empty inputs, and other result-deciding edges; probe assumptions against
   representative data and include those edges in differential checks. For
   differential checks over persisted tables or projections, inspect the actual
   schemas for autoincrement FKs, default wall-clock timestamps, and
   path/mtime-derived columns so natural keys and normalizations are declared up
   front.
4. **Capture only what needs persistence.** Amend an existing contract or create
   the requested artifact. Resolve contract-changing questions before dependent
   execution; drafts and unrelated investigation can continue. Identify remaining
   non-blocking uncertainty honestly.

## Output

For consultation, integrate decisions and acceptance evidence into the current
task. No separate file is required. For a durable spec, use the metadata convention
below and link existing decisions/evidence rather than restating them at length.
Keep the accepted outcome distinguishable from a proposed implementation. A
combined document can include both when that serves its readers.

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

This classification applies to a new or revised spec artifact; consultation
alone does not require one. Regardless of artifact choice, unresolved
authority, privacy, migration/recovery, or verification concerns must be resolved
before the dependent action. Do not downgrade an existing high-risk contract to
bypass unresolved concerns.

## Saved Contracts

Use `assets/spec-template.md` as an optional starting point at
`docs/specs/YYYY-MM-DD-<topic>-spec.md`, or update an existing contract. Rename,
combine, or omit sections to suit the work. Acceptance can use prose, examples,
a manual check, or a command; code formatting does not make it falsifiable.

Keep `date`, `topic`, `stage: spec`, and delivery `status` in frontmatter. New
artifacts also name the producing agent in `author` and record `risk_profile`
and `readiness`. `source` is optional provenance. Start unfinished work as a
draft; delivery status and readiness describe different things. Legacy documents
without risk/readiness remain routine/draft and need no invented attribution.

Give readers the problem, intended behavior, scope, relevant constraints, and
how success will be established. Keep unresolved decisions visible. Stable IDs
help when other artifacts need to cite individual criteria; they are optional.
Preserve existing cited identifiers rather than renumbering them for appearance.
A handoff belongs only where another consumer needs it.

For `high`, consult `references/high-risk-contract.md` for relevant failure and
authority concerns. The addendum is an optional set of prompts, not required
sections or scenario classes. Review the actual risks before declaring readiness;
a copied checklist or completion phrase is not review evidence.

## Verification And Review

For a saved spec, run:

```bash
python3 <skill-dir>/scripts/validate_spec.py docs/specs/<filename>.md
```

Fix the reported metadata and reference-integrity errors. The validator does not
assess acceptance quality, require a layout, or establish readiness.

Review whether the target is clear, its acceptance could detect a plausible
failure, and unresolved decisions affect dependent work. A blocking finding
identifies the concrete failure, missing decision, or inadequate evidence and
explains its consequence. Heading preferences and extra tables are not blockers.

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

Report supported readiness and meaningful limits. No exact completion phrase or
extra document is required.

## Resources

- `assets/spec-template.md` — saved contract scaffold.
- `references/uncertainty-triage.md` — unresolved-decision guidance.
- `references/high-risk-contract.md` and `assets/high-risk-spec-addendum.md` —
  risk-specific review guidance and optional prompts.
- `commands/workflows/spec.md` — explicit specification command wrapper.

## Sibling Skills

- `brainstorming` — explore genuinely unsettled direction.
- `write-plan` — sequence dependencies or rollout when an execution plan is needed;
  a complete contract does not automatically require a planning workflow.
- `first-principles` — resolve material architectural trade-offs.
- `deep-research` — gather missing external evidence.
