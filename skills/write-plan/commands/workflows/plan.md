---
name: workflows:plan
description: Turn a settled target (a write-spec contract, ticket, or clear request) into a seam-aware execution plan with task breakdown, files, ordered steps, and verification.
argument-hint: "[contract path, ticket, or clear request]"
---

# Plan The Build

This command requests a durable execution plan using the canonical `write-plan`
skill. Load it and use the conversation and `#$ARGUMENTS` as input. A clear ticket,
conversation, or existing contract can establish the target.

## Flow

- Resolve material scope/acceptance decisions before prescribing dependent
  work. Do not require another spec solely because work is non-trivial or coupled.
- Trace the relevant source and seam; reuse existing decisions and evidence.
  Sequence actual dependencies and relevant verification using the canonical
  skill's grounding guidance.
- Save the requested plan at `docs/plans/YYYY-MM-DD-<topic>-plan.md` or update
  the existing plan. Adapt `assets/plan-template.md` if useful, resolve author metadata,
  and classify the actual risk.
- For `high`, consult relevant high-risk guidance and review actual authority,
  recovery, compatibility, and proof concerns. Reuse a sufficient accepted
  contract; no separate spec or fixed review layout is required. Linked draft
  specs and plans may develop together. Before marking a high-risk plan ready,
  resolve material blockers and ensure an explicitly linked spec is high and
  ready. Review does not grant operational approval.
- Run `python3 <skill-dir>/scripts/validate_plan.py docs/plans/<filename>.md`.
  The validator resolves paths from the target plan's Git root; use `--repo-root`
  for relocated artifacts. Fix mechanical integrity errors; use review to judge
  feasibility and evidence.
- After drafting either routine or high-risk artifacts, launch a fresh independent
  review agent with the artifact, accepted requirements, source, and evidence in
  fresh context. Before readiness or dependent execution, complete review, resolve
  material blockers, and have the reviewer verify substantive fixes. Unrelated
  investigation and drafting can continue. Material revisions, including changes
  to acceptance or proof, require another fresh review; trivial editorial updates
  do not restart review.

Report the plan and meaningful readiness limits. A handoff section is optional;
there is no compulsory review menu or exact closing phrase. A plan-only request
ends with the plan. Continue implementation when already authorized, without
asking again merely because planning is complete.
