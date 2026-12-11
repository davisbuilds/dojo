Optional scaffold: use relevant sections or individual prompts where they best
serve the contract. Rename, combine, or omit them; tables, prose, and links to
existing evidence are equally valid. The scenario labels below are examples,
not a required taxonomy. Relevant risks still need resolution before dependent
actions.

## Authority And Safety

- State each actor's observable allowed and forbidden authority.
- State identity, authorization, policy, and evidence-freshness rules.
- State invariants across partial failure, retry, recovery, and unsupported
  external policy.

## Evaluation Scenarios

Choose observations that could disprove consequential claims; use stable IDs
when consumers need to cite scenarios and preserve existing cited identifiers.
Pair refusal checks with an allowed operation as a positive control.

- Negative: Forbidden behavior fails with no prohibited side effect.
- Recovery: Interrupted or partially completed work reaches a safe outcome.
- Concurrency: Concurrent or retried work preserves the contract invariants.
- Compatibility: Legacy or version-skewed state is rejected, contained, or migrated
  without widening authority.

## Readiness Review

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
