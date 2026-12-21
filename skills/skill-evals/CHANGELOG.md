# Changelog

## 3.1.1 - 2026-12-20

- Remove routing cases for the retired markdown-converter skill.

## 3.1.0 - 2026-12-15

- Compare release versions only for skills changed since the merge base, so a checkout that is only behind its base passes; fail explicitly when no merge base exists or a git query fails.

## 3.0.0 - 2026-11-25

- Require a dated version heading and a nonempty bullet when validating a skill release entry.

## 2.1.2 - 2026-11-23

- Use cli-design in routing examples that exclude the CLI design skill.

## 2.1.1 - 2026-10-23

- Keep sample routing exclusions grounded in the current catalog after Vercel retirement.

## 2.1.0 - 2026-10-06

- Add optional skill selection to the shared release-check function for focused CLI validation; existing whole-repository checks retain their behavior.

## 2.0.0 - 2026-10-06

- Separate packaging validity, lexical routing, model selection, and task-outcome evidence; make saved reports optional.
- Make heading, trigger wording, resource-map, and length heuristics opt-in via `--authoring-hints` and advisory in every mode. Warn on length only above 500 actual lines.
- Strict mode enforces directory/name identity and declared skill type alongside the existing metadata schema.
- Date reports at execution time, record whether authoring hints ran, and explicitly qualify their evidence scope.
- Align catalog health reporting with the strict metadata gate.

## 1.5.2 - 2026-09-24

- Remove the retired GitHub publishing skill from the expanded routing fixture.

## 1.5.1 - 2026-08-30

- Insert new entries below a changelog H1 title.

## 1.5.0 - 2026-08-17

- `bump_skill_version.py` now regenerates `skills.json` and cascades the catalog
  after a successful non-dry-run bump (behind a `--no-regen` escape hatch for
  batch bumps), so a bump no longer leaves generated artifacts stale for CI's
  `--check` to catch. Regeneration no-ops cleanly when the skill is bumped
  outside a dojo checkout (e.g. a global install).

## 1.4.1 - 2026-07-31

- Prune retired skills from `assets/trigger-collision-cases-expanded.json`.
  Four cases existed only to route to a now-retired skill and are removed;
  six `avoid` entries naming retired competitors are pruned.

## 1.4.0 - 2026-07-31

- `resource_map_present` recognizes `rules/` as a fifth resource directory.
  Five skills already shipped one, so their contents had been sitting outside
  validation entirely.
- `context_budget` gains a 250-line warn tier, conditional on the skill
  bundling `references/`. Length alone is not the defect; keeping detail inline
  when the skill already owns somewhere to put it is. Warn only -- no skill
  fails on it today.

## 1.3.0 - 2026-07-24

- Exempt append-only run memory (references/postmortems.md, references/executor-profiles.md) from the release-relevance check: a skill accumulates these as it is used, not as it is changed, so appending a lesson no longer forces a SemVer bump on an unchanged workflow.

## 1.2.1 - 2026-07-15

- Read the SKILL.md version via YAML (matching check_skill_versions) so quoted scalars and inline comments bump correctly; preserve quotes and inline comments on write.

## 1.2.0 - 2026-07-15

- Add bump_skill_version.py: bump a skill's SemVer and prepend a CHANGELOG heading in one command (major/minor/patch or --set), dogfooding the release-version contract.

## 1.1.0 - 2026-07-14

- Rewrite the trigger scorer: TF-IDF cosine over stemmed tokens with
  hyphenated-compound splitting, replacing token-overlap plus a hand-maintained
  stopword list. IDF now down-weights corpus-wide vocabulary automatically.
- Make ranking the default `--cases` assertion model (the top-scoring skill must
  be an expected trigger; each `avoid` must score below it). Add `--threshold`
  for the previous absolute-score model. `--from-triggers` is unchanged in
  contract.
- Support multi-skill `trigger` lists (route to any), empty-`trigger`
  match-nothing cases with a floor, and a `known_hard` case flag reported
  separately from real failures.
- Expanded collision fixture rises from 46/58 to 58/58 under ranking with no
  fixture assertions weakened.
- Score the skill vector on name + description only (declared triggers excluded),
  so `--from-triggers` stays a real check rather than matching a phrase against
  its own copy in the vector.
- Require a ranking winner to clear a small score floor, so a positive case with
  a single selected skill or an all-zero field cannot pass vacuously.
