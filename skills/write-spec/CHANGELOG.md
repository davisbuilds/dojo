# Changelog

## 4.0.0 - 2026-12-10

- Require a fresh independent review after drafting routine or high-risk artifacts, reviewer verification of substantive fixes, and a fresh review after material changes; trivial editorial updates do not restart review.
- Retain familiar template headings and detailed high-risk addenda as adaptable scaffolds, including optional tables and review records.
- Design saved artifacts for agent judgment: templates, headings, tables, IDs, and named critique rounds are optional. Review concrete outcomes, execution risks, and evidence.
- Limit validators to metadata, readable content, and explicitly used references; remove format requirements and prose heuristics while preserving CLI flags and legacy metadata support.
- Allow linked draft specs and plans to develop together; a ready high-risk plan still requires its explicitly linked spec to be high-risk and ready.

## 3.0.1 - 2026-12-10

- Require inspecting persisted table/projection schemas (autoincrement FKs, wall-clock defaults, path/mtime-derived columns) before declaring differential-comparison natural keys and normalizations.

## 3.0.0 - 2026-09-17

- Reuse accepted targets during consultation; make saved-contract handoffs optional while preserving acceptance and high-risk readiness checks.

## 2.2.0 - 2026-08-16

- Make high-risk ID enforcement incrementally adoptable: a legacy contract adopting `risk_profile: high` may use named success criteria and scenarios when it declares no SC-NN / EV-*-NN IDs; structural headings and readiness closure still apply, and once any ID exists the full class discipline is enforced so a partial retrofit fails rather than downgrading (including every success criterion carrying an SC-NN ID, not just one).

## 2.1.1 - 2026-08-14

- Anchor runnable script commands to <skill-dir> so they resolve outside a dojo checkout

## 2.1.0 - 2026-07-27

- Require non-degenerate acceptance bounds and edge-defined reference oracles
  for behavior-preserving work.

## 2.0.0 - 2026-07-22

- Require current-schema contracts to identify the producing agent in
  frontmatter while preserving validation compatibility for legacy specs.
- Preserve the detailed optional critique-subagent handoff for routine contracts
  while making critique closure mandatory only for high-risk contracts.
- Add a conditional high-risk contract and readiness protocol with stable
  criteria/scenario IDs, authority and safety outcomes, and critique closure.
- Extend deterministic validation for high-risk structure while preserving the
  lean routine path and mechanism-free spec boundary.

## 1.1.0 - 2026-07-11

- Add decision readiness and uncertainty triage before a contract can hand off to
  planning.
- Clarify that contract-affecting questions must close before planning, while
  bounded future uncertainty and out-of-scope choices are recorded honestly.
