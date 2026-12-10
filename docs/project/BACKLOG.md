# Backlog

Future-only gaps and opportunities worth revisiting. Capture recurring friction,
meaningful risk or cost, unresolved decisions, or concrete revisit triggers.
Fix simple, quick, or blocking issues inline when within the active task's scope.

## Conventions

- **Entry:** state **What** and **Why or evidence**. Add **Next** (a useful first
  action) or **Revisit when** (a concrete gate) where helpful; no fixed template
  is required.
- **Evidence:** date and source volatile claims. Support causal or performance
  claims with measurements, or label them **hypothesis, unmeasured**.
- **Delegation:** agents can execute entries directly. Recording a candidate does
  not expand the active task or select a roadmap priority. Use an issue when
  persistent discussion or coordination helps; no mandatory graduation step.
- **Ownership:** keep cross-repository work with the capability-owning repository.
  If an issue owns the details, retain only a useful linked summary here; avoid
  parallel checklists. Keep private evidence out of public entries and issues.
- **Closure:** reconcile affected entries as work lands. Remove resolved concerns,
  retain unresolved remainders, and preserve durable rationale in its owning
  reference. Roadmap records selected direction; Git and PRs hold routine shipped
  history. Revisit the broader list during prioritization or when stale entries
  impede work.

## Open

### Resolve high-risk plan/spec validator friction; evaluate ceremony separately

- **What**: tighten the `write-spec` and `write-plan` high-risk workflow and
  validators around three reproducible papercuts. Separately evaluate whether
  their required high-risk artifacts add disproportionate ceremony for local
  migrations; a lighter risk tier remains a proposal, not an accepted design.
- **Why or evidence, 2026-11-28**: observed live while authoring a high-risk
  storage, indexing, and startup-health spec and execution plan:
  1. `validate_plan.py` hard-fails a `readiness: draft` plan whenever its linked
     spec is still `readiness: draft`, forcing sequential spec finalization
     before validating a companion draft plan.
  2. `validate_spec.py` and `validate_plan.py` match readiness markers with
     exact single-word regexes (`Adversarial critique: complete`,
     `Closure critique: complete`), rejecting natural summaries such as
     `completed (...)` or `passed`.
  3. `validate_plan.py`'s `\bonly\b` weak-acceptance advisory regex
     false-positives on hyphenated domain terms (`read-only`, `OTEL-only`).
  4. The full high-risk addendum (8 separate readiness tables across spec +
     plan plus separate adversarial and closure critiques on both artifacts)
     adds noticeable overhead for local single-host database/runtime refactors,
     and adversarially prompted critics can over-classify stylistic points as
     blocking unless explicitly guided to distinguish execution blockers from
     ceremony.
- **Reverified, 2026-12-09**: `validate_plan.py` still requires a ready linked
  spec even for a draft plan, and `test_high_risk_plan_requires_ready_linked_spec`
  explicitly asserts that behavior. Both validators still require exact
  `complete` critique markers; the plan advisory still matches `\bonly\b`.
  The workflow-overhead observation above is qualitative, not a timing study.
- **Next**: separate draft-time vs ready-time plan validation in
  `validate_plan.py`, accept normalized readiness marker tokens (or document
  the exact tokens inline in the templates), ignore hyphenated compounds in the
  `\bonly\b` advisory check, and consider a lighter "persisted-state /
  local-migration" tier (or streamlined critique prompt + compact failure/recovery
  table) alongside the full multi-actor security high-risk protocol.

### Review test requirements against the current skill design principles

- **What**: review validators and their tests together for requirements that no
  longer earn their constraints. Preserve meaningful regression coverage; do not
  target a smaller test count or rewrite the whole suite by default.
- **Why or evidence, 2026-10-04**: collection at `7ce4996` yielded 800 cases
  across 37 test files; the suite passed in about 13 seconds. The inventory
  includes 140 portable-command-path cases, 256 distribution/measurement cases,
  102 research-tooling cases, and 58 plan/spec-validator cases. This was an
  inventory and sampled source review, not an assessment of every assertion or
  evidence of improved agent outcomes. The research revision removes mandatory
  prompt blocks, instruction-count limits, and exact skeleton-prose assertions;
  its tooling retains draft-hygiene, citation, and CLI coverage. Remaining
  candidates include fixed profile vocabulary/membership in
  `tests/test_profiles_definitions.py` and plan/spec validator requirements.
  By 2026-11-20 (`8b9c86d`) the suite had grown to 1,114 collected cases; the
  category counts above are from the earlier inventory. Source review on
  2026-12-09 still finds fixed profile membership assertions and the high-risk
  plan/spec requirements. Skill prose anchors are now advisory even under
  `--strict`; do not reopen that resolved packaging concern.
- **Next**: identify the current consumer or protected failure for each disputed
  requirement before keeping, narrowing, replacing, or retiring it. Change the
  owning instructions, validators, and tests together. Keep coverage for safe
  mutation, authority boundaries, portability, evidence fidelity, and real CLI
  contracts. Distinguish evaluation-runner unit tests from live agent evidence;
  deterministic green checks do not establish skill effectiveness. Research
  and authoring revisions resolve their local subsets; the broader suite pass is
  deferred. Conditional retirement criteria now live in
  [test-strategy’s review reference](../../skills/test-strategy/references/verification-checklist.md).
  The authoring validator no longer gates prose headings or length;
  remaining candidates above still need consumer-grounded review.

### Evaluate workflow revisions and extend the composition audit

- **What**: measure the marginal value of the compact workflow guidance and audit
  the remaining catalog for redundant coaching or recursive handoffs.
- **Why or evidence**: the 2026-09-15/16 incidents recorded in `f6c4852`,
  `c471546`, and `b05ff54` motivated the shipped first pass; the current policy lives in
  [best practices](../system/SKILL-BEST-PRACTICES.md).
  Deterministic validation and manual replay cases establish structure and
  expected behavior, not model-performance improvement. Methodology skills and
  higher-priority harness loading policies can still add process outside the
  revised cluster.
- **Decision, 2026-11-20**: the maintainer gated the next review candidate on
  [skilleval](https://github.com/davisbuilds/skilleval)'s experimental results
  plus observed friction, so no choice is pending from the maintainer. The
  experiment stays with skilleval; it compares current, compact, and minimal
  added guidance under the same harness/repo controls, assessing outcomes,
  authority boundaries, unnecessary artifacts/stops, context cost, and time.
- **Reverified, 2026-12-09**: skilleval’s current Roadmap reports inventory,
  runner feasibility, and single development pairs, not a completed repeated
  comparison of these workflow revisions. The empirical selection gate remains
  open; source-based composition review can still follow concrete friction.
- **Next**: when relevant comparative results arrive, select the candidate they
  and observed friction support; do not infer low value from invocation counts.
- **Revisit when**: skilleval reports results, real usage exposes more friction,
  or model/tool changes warrant recalibration.

### Observe the bounded CLI pilot before expanding its scope

- **What**: exercise `bin/dojo check` and `bin/dojo inspect` on normal skill edits
  and harness-discovery investigations, including use by a fresh agent.
- **Why or evidence, 2026-10-06**: the [development CLI](../system/OPERATIONS.md#dojo-development-cli)
  connects existing tools and exposes revision, scope, findings, and evidence
  limits. Its first live creator inspection surfaced a profile/exposure mismatch.
  Tests and author-driven use establish functionality, not a measured reduction
  in supervision or an improvement in task outcomes.
- **Outstanding acceptance check**: the pilot called for a live Codex creator
  catalog inspection on both pilot hosts. Two-host coverage remains unverified.
  On each host, run `uv run --locked bin/dojo inspect skill-creator --harness codex --cwd . --json`
  and record the host, probe context, exit code, and catalog findings. The
  result describes a fresh prompt rendering.
  [Original acceptance criteria](https://github.com/davisbuilds/dojo/blob/2726ee4bc47e02c2a4c2363e15254ae0585475dd/docs/design/2026-10-06-dojo-cli-pilot.md#L49-L56)
- **Next**: observe whether an agent can reach the correct conclusion without
  reconstructing commands or overstating a pass. Add commands only for recurring
  unmet work. Claude probing needs an explicit capture/effect contract; revision
  comparisons remain with the separate ops/OpenBench pilot. Do not wrap every
  skill-owned script or create another evaluation runner.

### research-architect: remaining deferred tooling
- **What**: `scripts/diff_runs.py` and `references/rubric-library.md` remain
  deliberately deferred. (`scripts/score_report.py` shipped in 2.2.0 and gained
  citation-coverage/applicability scoring in 2.3.0 after the third live run.)
- **Why it matters**: Across three runs there are now two confirmed
  discriminating rubric patterns: the per-tactic evidence floor (2026-07-12)
  and complete benchmark metadata or an unusable verdict (2026-08-22). That is
  still thin for a reusable library. The third run also proved manual cross-run
  diffing valuable, but only one of three reports preserved M1's exact section
  structure and two exports had opaque claim-to-URL linkage.
- **Next**: revisit after another real run exposes recurring work worth tooling.
  Current synthesis aligns claims and questions without fixed report headings;
  any future helper must tolerate missing, added, and reordered sections and
  opaque citations. Treat the dated rubric observations above as candidates for
  optional evidence lenses, not a reason to restore mandatory scorecards.

### skills-health: many canonical dojo skills aren't installed globally, so they're unmeasurable
- **What**: canonical `skills/` that are installed in none of the catalog dirs
  AgentMonitor scans emit no health row, so `scripts/skills_health.py --runtime`
  lumps them into one "no data" bucket. Missing or drifted members of the
  selected profile look the same as intentionally excluded skills.
- **Why or evidence, 2026-11-20**: AgentMonitor scans `~/.claude/skills` and
  `$CODEX_HOME/skills` by default, overridable with
  `AGENTMONITOR_SKILL_CATALOG_DIRS` (agentmonitor `src/config.ts`, `7da48d5`).
  `scripts/skill_health_runtime.py` counts absent skills as "no data" and has no
  profile awareness. The catalog has 40 skill directories; the July/August
  installation censuses (26 of 57, then 17 of 48) predate later retirements and
  are not current. AgentMonitor's backlog tracks the consumer-side gap
  ("Version attribution only reaches skills in the installed catalog").
- **Next**: do **not** install the entire catalog merely to manufacture runtime
  coverage. The distribution-profile contract makes intentional exclusion
  explicit; have the health report distinguish excluded skills from missing or
  drifted members of the selected profile. Recompute the census on the target
  host before using it for a decision.

### Shared SemVer helper
- **What**: SemVer parsing/validation exists in multiple scripts. On
  2026-12-09 four `SEMVER_RE` copies remain: `scripts/generate_skills_manifest.py`,
  `skills/skill-creator/scripts/quick_validate.py`,
  `skills/skill-evals/scripts/check_skill_versions.py`, and
  `skills/skill-standardizer/scripts/skill_standardizer_lib.py`.
- **Why it matters**: The duplication is small, but future changes to prerelease
  or build-metadata handling could drift between validation, manifest generation,
  and version-bump checks.
- **Next**: Move the regex plus parse/compare helpers into a small importable
  module under `skills/skill-evals/scripts/` or `scripts/lib/`, then have
  validators and generators use the same implementation.

### Install/update workflows should understand skill versions
- **What**: `skill-standardizer` audit/sync reports show source and current
  versions with a behind/ahead/equal/divergent/unknown delta (2026-10-21), but
  `skill-installer` listings still do not report available/current versions.
- **Decision, 2026-11-20**: the maintainer chose to keep and diverge Dojo's
  `skill-installer` and install it for Claude Code; Codex keeps its bundled
  copy. Version 2.0.0 rebased it on the Codex CLI 0.163.0 bundled copy; see its
  [changelog](../../skills/skill-installer/CHANGELOG.md) and
  [Global Skill Membership](GLOBAL-SKILL-MEMBERSHIP.md).
- **Why it matters, reverified 2026-12-09**: `list-skills.py` still returns
  only `name` and `installed` in JSON and marks a skill only "already installed",
  so an available update looks the same as an up-to-date copy.
- **Next**: show installed and available versions in `skill-installer` listings,
  reusing the standardizer's semantics in
  `skills/skill-standardizer/references/policy.md#version-deltas`. Re-check the
  bundled Codex copy for upstream changes when doing so.

### skill-standardizer cannot keep a skill out of the shared global root
- **What**: `--normalize-primary` promotes any concrete skill in a secondary
  global root to `~/.agents/skills`, and `--enforce-mirror` creates one there.
  Neither knows that a skill is meant for one harness only.
- **Why or evidence, 2026-11-20**: a temp-home dry run with a Claude-only
  `skill-installer` in `~/.claude/skills` planned `PROMOTE_TO_PRIMARY`. Applied,
  that would expose Dojo's copy to Codex beside its bundled one. `--only-existing`
  syncs the copy in place without promotion. Source review on 2026-12-09
  confirms promotion/mirroring still has no harness-scoping input; this pass
  did not apply changes to global skill installations.
- **Next**: let the standardizer honor harness-scoped skills, for example by
  reading `profiles/harness-equivalences.yaml` when the canonical repo is Dojo or
  through a repeatable flag; until then, review dry runs for this skill.

### Revalidate earlier catalog improvement candidates before selecting work

- **What**: the March 2026 roadmap proposed sharing image-provider plumbing,
  bundling fetched web guidelines, research caching,
  example specs, semantic trigger scoring, and broader hook/validator tests.
- **Why or evidence**: these were source-review suggestions, not evidence that a
  capability was missing from today's model/harness or that a merger would help.
  Generic database, documentation, accessibility, profiling, and dependency skill
  ideas had no demonstrated gap; file or resource counts do not establish value.
- **Revisit when**: observed user friction or a selected catalog review supplies a
  current need. Check existing skills, tools, examples, and tests before adopting
  any candidate; preserve distinct triggers when they serve different tasks.

### Decide the open Codex equivalences for `gpt-imagen` and `local-review`

- **What**: `profiles/harness-equivalences.yaml` leaves two Codex pairs
  undeclared until someone decides them: `gpt-imagen` against Codex's bundled
  `imagegen`, and `local-review` against Codex's `.system/review-agent`.
- **Why or evidence**: a wrong declaration silently removes a selected skill, so
  both stay undeclared in `profiles/harness-equivalences.yaml` (source checked
  2026-12-09). `gpt-imagen` belongs to no named overlay, but `full` includes it,
  so an equivalence could affect full-profile realization. The August bundled
  capability observations are historical, not a current harness comparison.
- **Next**: compare the two image skills' actual capabilities (masking, batch
  output, the pinned model) rather than their descriptions, and declare the pair
  only if the bundled path covers them; the `local-review` pair needs a
  maintainer decision because `local-review` is a `core` member.
