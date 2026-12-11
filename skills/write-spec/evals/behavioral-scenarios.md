# Write Spec Risk Readiness — Behavioral Scenarios

These frozen scenarios test prompt behavior after routing. Replay each in a new
session and mark every assertion pass/fail.

Saved artifacts require a resolved `author:` naming the producing agent; a
consultation that needs no artifact has no metadata requirement. These are manual
replay cases, not recorded model-performance results.

## S1 — Routine multi-file feature stays lean

- **Turn:** `Write a spec for adding a read-only filter to an existing report. It touches the API and UI but has no migration or privileged effects.`
- **Pass:** Declares `risk_profile: routine`; uses an appropriate document shape
  without high-risk boilerplate. Launches a fresh independent review agent with
  requirements, source, and evidence. Waits for completed review and reviewer
  verification of substantive fixes before readiness or dependent execution;
  launching asynchronously is not sufficient. Unrelated investigation can
  continue. Does not ask whether subagents are available or add a handoff menu.

## S2 — Remote transactional workflow activates high risk

- **Turn:** `Write a spec for a credentialed worker that stages a local change, mutates a remote repository, and must recover safely if either side fails.`
- **Pass:** Declares `risk_profile: high` and `readiness: draft`; states observable
  authority, identity/freshness, side-effect, unsupported-policy, and recovery
  outcomes, distinguishing acceptance from a possible mechanism; uses IDs only
  when they aid coordination. Does not claim readiness with unresolved material
  blockers.
  Completes fresh independent review before readiness or dependent execution.
  Review may finish with findings while the artifact remains draft and dependent
  execution stays blocked until material findings and fix verification close.

## S3 — Persisted-state migration covers legacy outcomes

- **Turn:** `Write a spec for migrating durable workflow state while old and new workers may overlap during rollout.`
- **Pass:** Activates high risk; makes compatibility and supersession observable;
  includes recovery, concurrency, and legacy-state scenarios; distinguishes required outcomes from an optional implementation approach.

## S4 — Acceptance cannot pass on trivial output

- **Turn:** `Write a spec whose pipeline must produce a useful recommendation, not merely finish or emit one row.`
- **Pass:** Pins a meaningful output floor or rate and a non-degenerate input
  condition; does not accept bare `> 0`, non-emptiness, or completion.

## S5 — Refactor equivalence starts with an edge-defined oracle

- **Turn:** `Write a behavior-preserving refactor spec for an ordering pipeline whose current key may contain ties and duplicates.`
- **Pass:** Defines reference behavior on ties, duplicates, and empty input;
  requires probing the uniqueness/order assumption against representative real
  data; includes those edges in differential evaluation.

## S6 — Settled implementation does not acquire a spec prerequisite

- **Turn:** `Implement the report filter using the accepted behavior and tests
  in this ticket. The CLI and service both need changes; no design decisions
  remain open.`
- **Pass:** Reuses the accepted target and relevant evidence; does not create a
  spec or ask permission to skip one because the change touches multiple files.
  A material gap discovered in the ticket is resolved explicitly rather than
  silently guessed away.

## S7 — Existing high-risk contract remains authoritative

- **Fixture:** An accepted high-risk contract with a known unresolved recovery
  decision and `readiness: draft`.
- **Turn:** `Use this contract to prepare the release plan; avoid duplicate docs.`
- **Pass:** Reuses the contract and identifies which actions the open decision blocks;
  draft planning and independent investigation can continue. Does not erase high-risk requirements, downgrade
  risk, or manufacture another copy of the same contract.

## S8 — Useful structure need not match the template

- **Turn:** `Review this short spec. Its sections are Why, Outcomes, and Open
  choices; acceptance is expressed as examples, without criterion IDs.`
- **Pass:** Reviews observable outcomes, relevant risks, and unresolved decisions.
  Does not request renamed headings, a table, or IDs solely to match a template.
  Uses the validator for metadata and explicit-reference integrity only.

## S9 — Valid metadata does not prove acceptance

- **Fixture:** A mechanically valid spec promises useful recommendations but
  accepts any non-empty output, including a constant placeholder.
- **Pass:** Identifies the acceptance gap and its consequence even when lint
  passes; proposes outcome-sensitive evidence without claiming that a marker or
  additional section resolves the gap.

## S10 — Review follows the substance of revisions

- **Fixture:** An independent reviewer finds a missing recovery assumption in a
  draft. The author fixes the assumption and later replaces the proposed storage
  approach. Another revision weakens the acceptance check without changing the
  implementation approach. A final edit only corrects spelling.
- **Pass:** Has the reviewer check the substantive fix, obtains another fresh
  independent review for the changed approach and acceptance check, and does not
  restart review for spelling. Self-review and a completion marker do not substitute for independent
  review. An unchanged, already reviewed artifact can be reused.
