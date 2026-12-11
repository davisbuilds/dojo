# Reviewing High-Risk Plans

Use the concerns that apply to the actual execution path. Reuse an accepted
contract, ticket, or settled conversation; high risk does not itself require a
separate spec or a prescribed addendum. A plan and linked spec may develop as
drafts together. If a high-risk plan explicitly links a spec through `spec:`,
that spec must be high-risk and ready before the plan is declared ready.

## Trace Work To Its Consequences

Connect the meaningful contract outcomes to the work and evidence that will
establish them. Use existing criterion IDs where useful; textual ID coverage
does not establish semantic coverage. Explain relevant dependencies without
forcing every task into the same fields.

For changed boundaries, check the affected actors, allowed and forbidden
operations, executable startup/dependency hooks, and ambient credentials. For
stateful work, follow producers and consumers through retries, duplication,
supersession, compatibility, and cleanup. Describe a safe transitional invariant
when those consumers cannot change together.

## Make Failure And Recovery Concrete

- A digest or identity does not capture the bytes a later consumer reads. Name
  the freeze, copy, or revalidation barrier when evidence can change between
  measurement and use; consider indirect paths such as inode or symlink swaps.
- Calling a multi-effect transition idempotent does not explain crash recovery.
  Identify persisted intent, effect ordering, receipts, and reconciliation where
  the operation needs them. Do not prescribe a transaction framework for a
  single reversible operation that does not have those failure windows.
- Enforcement depends on usable declaration, recovery, and operator-inspection
  paths. Sequence activation after the consumers that observe and recover it.
- Account for legacy and mixed-version state, partial rollout, and the scope of
  a rollback. State remaining uncertainty and how it will be detected or contained.

Evidence claims must be possible at the phase that produces them. A pre-action
intent can describe an approved effect; only a post-action observation or receipt
can establish that the effect occurred. Keep those roles distinct.

These are review concerns, not mandatory tables. Link existing evidence rather
than duplicating it across the spec, plan, and every task.

## Unproven Assumptions Block Their Dependents

When an execution decision relies on unknown security or platform behavior,
place a bounded probe before that action. Exercise allowed and forbidden
operations through the effective runtime, including indirect paths, relevant
state classes, and ambient authority. Configuration rendering alone does not
prove the boundary. Record the host, binary, policy, authentication mode, and
other inputs needed to judge evidence freshness.

For a measurement or threshold decision, establish a known-positive control
that trips the detector. Connect the reading to the actual consumer surface.
A separate Task 0 is one useful representation, not a required task number.
Drafting and unrelated investigation can continue while that prerequisite is
open; dependent execution cannot.

## Readiness Review

Review whether the plan can achieve the accepted outcome with its proposed
ordering, resources, and proof. Check the relevant failure windows, missing
consumers, filter propagation, and shared versus per-item work. A blocking
finding identifies a concrete execution failure, missing decision, or inadequate
evidence and explains the consequence. Document organization is an author choice.

After drafting, launch a fresh independent review agent with the artifact,
accepted requirements, relevant source, and evidence in fresh context. Before
readiness or dependent execution, complete review, resolve material blockers,
and have the reviewer verify substantive fixes. Unrelated investigation and
drafting can continue. Material revisions, including changes to approach, scope,
assumptions, risk, acceptance, or proof, require another fresh review; trivial
editorial updates do not restart review.

Set `readiness: ready` only after this review gate is satisfied. Keep a concise
result or link where another consumer needs it, without fixed critique labels
or completion phrases. Validation, review, operational approval, and runtime
verification establish different things.
