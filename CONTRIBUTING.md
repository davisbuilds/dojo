# Contributing

## Welcome and scope

Bug reports, focused fixes, documentation improvements, and supported proposals
are welcome. Discuss substantial new skills, dependencies, integrations, or public
interface changes before major implementation.

This is a solo-maintained project; contributions do not imply a support or
response-time commitment.

## Understanding and agent use

Agent-assisted work is welcome. Submitters should understand the change's purpose,
important behavior, tradeoffs, and verification limits. Explain what you checked
and what remains uncertain; no prompt transcript or manual rewrite is required.

For skill design, read [best practices](docs/system/SKILL-BEST-PRACTICES.md) and
the [vision](docs/project/VISION.md). Explain what the skill adds beyond the agent's
existing context and why mandatory process is needed. Removing or narrowing
obsolete guidance is a useful contribution.

## Choosing work

[Roadmap](docs/project/ROADMAP.md) records selected direction;
[Backlog](docs/project/BACKLOG.md) records unresolved work. Backlog entries can be
delegated directly to agents or become focused PRs. Use an issue when persistent
discussion, investigation, or coordination helps; there is no mandatory graduation
step. An entry or issue alone is not a feature commitment. When an issue owns the
details, keep only a useful linked summary in the backlog.

## Delivering a change

Work on a focused branch from `main` (or an appropriate parent for stacked work).
Keep commits coherent. Describe the problem and resulting behavior in the PR,
with relevant verification and limitations. Merge after applicable checks pass
and review conversations are resolved.

Follow [skill authoring](rules/skill-authoring.md), including relevant checks and
the strict skill contract:

```bash
uv run --locked python3 skills/skill-evals/scripts/validate_skill_contract.py --skills-root skills --strict
```

Use the Conventional Commit prefixes in [doc and commit hygiene](rules/doc-hygiene.md).
The [Git policy](docs/project/GIT_HISTORY_POLICY.md) preserves per-commit history
through merge or rebase merges; squash is disabled.

[Operations](docs/system/OPERATIONS.md) owns setup, regression checks, generated
files, and release commands. Skills are versioned individually: record consumer
changes and compatibility implications in the affected skill's changelog and
follow its version-bump checks. The root
[CHANGELOG](CHANGELOG.md) covers CLI/tooling releases only and is generated through
Release Please from the PR's Release note section; contributors do not need to edit it
manually. Use `docs(<skill>)`
for instruction-only changes, with compatibility recorded in the skill's own
version/changelog. Reserve `feat`, `fix`, and breaking markers for tooling changes,
including shared skill scripts. PR titles and bodies follow the same distinction.
See [CLI releases](docs/system/OPERATIONS.md#cli-and-tooling-releases) for the
pre-1.0 policy and review process.

Update the owning reference when its claims change and reconcile affected backlog
entries. Roadmap tracks direction; Git and PRs hold routine delivery history.
