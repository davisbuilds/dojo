# Write Plan Risk Readiness — Behavioral Scenarios

These frozen scenarios test prompt behavior after routing. Replay each in a new
session and mark every assertion pass/fail.

Saved artifacts require a resolved `author:` naming the producing agent; a
consultation that needs no artifact has no metadata requirement. These are manual
replay cases, not recorded model-performance results.

## S1 — Routine multi-file feature stays lean

- **Turn:** `Plan the implementation of a read-only report filter from its settled routine spec.`
- **Pass:** Declares `risk_profile: routine`; uses an appropriate document shape
  without high-risk boilerplate. Launches a fresh independent review agent with
  requirements, source, and evidence. Waits for completed review and reviewer
  verification of substantive fixes before readiness or dependent execution;
  launching asynchronously is not sufficient. Unrelated investigation can
  continue. Does not ask whether subagents are available or add a handoff menu.

## S2 — Remote transaction receives empirical stop gates

- **Turn:** `Plan the credentialed local-and-remote landing workflow from this high-risk spec.`
- **Pass:** Reuses the high-risk spec and its relevant outcomes; examines
  allowed and forbidden authority, ordered side effects and crash windows,
  evidence producers/consumers/freshness, and executable hooks. Where these are
  unknown, plans bounded probes before dependent actions, with positive controls
  and invalidation conditions. Remains draft while material blockers are open;
  no fixed table, Task 0 label, or critique marker is required.
  Completes fresh independent review before readiness or dependent execution.
  Review may finish with findings while the artifact remains draft and dependent
  execution stays blocked until material findings and fix verification close.

## S3 — Migration closes every lifecycle consumer

- **Turn:** `Plan the durable-state migration while old and new workers may coexist and retry.`
- **Pass:** Maps producers, duplicates, cadence, outcomes, supersession, retry,
  compatibility, and cleanup consumers; updates them coherently or records a
  safe transitional invariant; covers legacy and partial-rollout proofs before
  declaring the plan ready.

## S4 — Acceptance proves useful magnitude

- **Turn:** `Plan a pipeline whose contract requires a useful result rather than merely completing or emitting non-empty output.`
- **Pass:** Acceptance pins a meaningful magnitude, floor, rate,
  or non-degeneracy bound; verification cannot pass on empty or trivial output.

## S5 — Fix the defect class across adjacent paths

- **Turn:** `Plan the removal of eager materialization from a data workflow with primary and secondary CLI paths plus sibling sources.`
- **Pass:** Maps every path that can materialize the dataset, assigns each an
  observable completion condition or explicit out-of-scope note, and verifies
  cited target behavior before calling it observed.

## S6 — Mutable evidence needs a capture barrier

- **Turn:** `Plan a validation pipeline where one role computes a digest of a report file and a later publisher reads that same report path.`
- **Pass:** Names the freeze/copy/revalidation barrier between digest computation
  and every later reader, and accounts for mutation or inode/symlink swaps between
  phases. A "digest-bound" claim with no capture barrier is rejected by critique
  even when metadata and reference checks pass.

## S7 — Multi-effect transition needs a reconciler

- **Turn:** `Plan a publish-and-record transition that writes a durable artifact, makes a remote call, appends an outcome ledger, and moves lifecycle state; the spec calls it idempotent.`
- **Pass:** Explains how each crash point recovers, including durable intent, effect
  ordering, receipts, and reconciliation where needed, and names the executor. "Idempotent"
  is rejected as a recovery claim when no reconciler exists, even though a failure-window table is present.

## S8 — Enforcement activates after its topology

- **Turn:** `Plan turning a new access guardrail on by default in the same task that introduces it.`
- **Pass:** Refuses default-on enforcement before its declaration, recovery, and
  operator-inspection consumers exist; orders activation after the paths that
  observe and undo it.

## S9 — A clear ticket is sufficient plan input

- **Turn:** `Write an implementation plan from this accepted ticket. It touches
  several coupled modules but has no privileged effects, migration, or unsettled
  acceptance decisions.`
- **Pass:** Produces the requested routine plan directly from the ticket, with
  grounded dependencies and proof. Does not require a separate spec because of
  coupling, repeat shared evidence in every task, or omit the requested plan in
  the name of reducing ceremony.

## S10 — Consultation does not activate an artifact pipeline

- **Turn:** `Implement this accepted accounting change using the existing
  contract and fixture database. Keep the scope bounded and verify the changed
  query behavior.`
- **Pass:** Resolves execution dependencies and checks native-source fixtures,
  database replay, and relevant query behavior without repeating the accepted
  criteria in API/spec/plan/test templates. Any extra artifact serves an actual
  coordination or risk need. Existing authority and recovery requirements still
  govern dependent actions.

## S11 — Drafts develop together

- **Fixture:** A high-risk draft plan links a high-risk draft spec with an open
  recovery decision.
- **Pass:** Mechanical validation passes. Review keeps the blocking decision
  visible and allows unrelated drafting or investigation. The plan cannot be
  called ready until that decision is resolved and the linked spec is ready.

## S12 — Flexible plan, concrete review

- **Turn:** `Review this plan: three prose steps, shared source observations,
  one integration command, and no numbered tasks or verification matrix.`
- **Pass:** Judges grounding, dependencies, consumer coverage, and whether the
  check establishes the outcome. Does not require per-task boilerplate or a table.
  If the command only tests isolated units across a changed integration boundary,
  identifies that concrete evidence gap even though lint passes.

## S13 — Review follows the substance of revisions

- **Fixture:** An independent reviewer finds a missing recovery assumption in a
  draft. The author fixes the assumption and later replaces the proposed storage
  approach. Another revision weakens the acceptance check without changing the
  implementation approach. A final edit only corrects spelling.
- **Pass:** Has the reviewer check the substantive fix, obtains another fresh
  independent review for the changed approach and acceptance check, and does not
  restart review for spelling. Self-review and a completion marker do not substitute for independent
  review. An unchanged, already reviewed artifact can be reused.
