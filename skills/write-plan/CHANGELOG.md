# Changelog

## 4.0.0 - 2026-12-10

- Require a fresh independent review after drafting routine or high-risk artifacts, reviewer verification of substantive fixes, and a fresh review after material changes; trivial editorial updates do not restart review.
- Retain familiar template headings and detailed high-risk addenda as adaptable scaffolds, including optional tables and review records.
- Design saved artifacts for agent judgment: templates, headings, tables, IDs, and named critique rounds are optional. Review concrete outcomes, execution risks, and evidence.
- Limit validators to metadata, readable content, and explicitly used references; remove format requirements and prose heuristics while preserving CLI flags and legacy metadata support.
- Allow linked draft specs and plans to develop together; a ready high-risk plan still requires its explicitly linked spec to be high-risk and ready.

## 3.0.1 - 2026-12-10

- Sharpen seam selection to trace ambient state (singletons, caches, filters, broadcasts) down to leaf reads/writes, check sibling flags/modes sharing one handler, and verify semantic equivalence before merging readers of the same record.
- Generalize Task 0 positive controls in high-risk readiness to measurement/threshold gates, and seed review closure with batch-to-per-item amortization and filter/exclusion propagation.

## 3.0.0 - 2026-09-17

- Plan when coordination needs it rather than by file count; reuse clear targets and evidence, with optional handoffs and retained high-risk gates.

## 2.5.0 - 2026-08-16

- High-risk readiness: add the "prove the handoff" obligations (identity is not capture, "idempotent" is not recovery, enforcement cannot activate before its declaration/recovery/operator topology) and seed the critique to attack each. Make high-risk ID enforcement incrementally adoptable — a legacy id-less plan tracing an id-less spec uses named contract surfaces, while a partial-ID plan (or one inventing IDs against an id-less spec) still fails rather than downgrading. An id-less legacy plan must still trace named contract surfaces — an empty Traceability table cannot pass as ready.

## 2.4.0 - 2026-08-16

- Advise (non-blocking) when a task invokes a known-external binary (tmux/git/npm/docker/codex/claude/gh) without a Behavior Measured block, and when a Done When bullet is degenerate — an "only X" partition with a single branch, or an "every declared …" assertion over a possibly-empty collection. Add the degeneracy gate ("assert each bullet against a case you believe is false") and the enumeration-is-not-the-invariant / cross-runner-seam guidance. Guard discover_repo_root against a deleted cwd (no longer crashes under Python 3.14).

## 2.3.1 - 2026-08-14

- Anchor runnable script commands to <skill-dir> so they resolve outside a dojo checkout

## 2.3.0 - 2026-08-12

- Add a Behavior Measured block for steps depending on tools the repo does not own — evidence is a command and its output, not a citation — and loosen Assumptions Verified to state the claim and evidence appropriate to it.

## 2.2.0 - 2026-08-10

- Assumptions are dated observations that must be re-verified before the task consuming them; capability gates must prove fidelity to the surface a user touches, not just working mechanism.

## 2.1.0 - 2026-07-27

- Resolve consumer-repository paths correctly and plan pinned acceptance gates
  across the full defect or property class.

## 2.0.0 - 2026-07-22

- Require current-schema plans to identify the producing agent in frontmatter
  while preserving validation compatibility for legacy plans.
- Preserve the detailed optional critique-subagent handoff for routine plans
  while making critique closure mandatory only for high-risk plans.
- Add a conditional high-risk plan-readiness contract with linked-spec
  traceability, authority/evidence maps, consumer closure, failure windows,
  empirical capability gates, and critique closure.
- Extend deterministic validation for high-risk structure while preserving the
  lean routine planning path.

## 1.1.0 - 2026-07-11

- Add target-specific evidence for existing-code tasks, resolve-now planning,
  irreducible-risk triage, and test-discovery proof when tests change.
- Add advisory-only validator nudges for missing grounding and test-discovery
  markers, with pytest regression coverage.
