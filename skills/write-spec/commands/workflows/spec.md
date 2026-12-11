---
name: workflows:spec
description: Write a falsifiable contract (the target) from a feature request, ticket, or approved design summary — before sequencing the build.
argument-hint: "[feature, ticket, or approved design summary]"
---

# Spec A Feature Or Change

This command requests a durable contract using the canonical `write-spec` skill.
Load it and use the conversation and `#$ARGUMENTS` as input. Ask only for material
missing decisions; resolve repository facts directly.

## Flow

- Reuse or amend an accepted contract when it already covers the target.
- State falsifiable outcomes and relevant failure/authority behavior. Resolve
  blocking contract decisions before calling the target ready.
- Save the requested artifact at `docs/specs/YYYY-MM-DD-<topic>-spec.md` or update
  the existing contract. Adapt `assets/spec-template.md` if useful, resolve author
  metadata, and classify the actual risk.
- For `high`, consult relevant high-risk guidance. Review concrete failure,
  authority, recovery, and evidence concerns; use independent review when useful
  and authorized. Resolve material blockers before setting `readiness: ready`;
  neither a fixed layout nor named critique rounds establish readiness.
- Run `python3 <skill-dir>/scripts/validate_spec.py docs/specs/<filename>.md`.
  Fix mechanical integrity errors. Judge acceptance and readiness through review.

Report the saved artifact and meaningful readiness limits. Handoff content is
optional and describes a real next action, not a required menu. Do not start a
planning workflow merely because the spec is complete. A spec-only request does
not authorize implementation; continue further work only within existing scope.
