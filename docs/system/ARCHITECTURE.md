# Architecture

## High-Level Flow

1. Skills live in `skills/<name>/` directories, each anchored by a `SKILL.md` file.
2. Hooks in `hooks/` enforce quality gates and inject context at session boundaries and tool events.
3. The manifest generator reads all `SKILL.md` frontmatter and writes `skills.json` for machine consumption.
4. Agents trigger skills based on the `description` field in frontmatter, then follow the body instructions.
5. Command wrappers in `commands/` provide deterministic slash-style entrypoints for harnesses that support them.

## Skill Structure

```
skill-name/
├── SKILL.md           # Required: YAML frontmatter + Markdown instructions
├── CHANGELOG.md       # Required alongside a version bump (see Validation Pipeline)
├── commands/          # Optional: command-wrapper docs for slash-style entrypoints
├── scripts/           # Optional: executable Python/Bash code
├── evals/             # Optional: trigger-cases.json + behavioral-scenarios.md (see Test Tiers)
├── references/        # Optional: documentation looked up on demand
├── rules/             # Optional: standing constraints that apply whenever the skill is active
└── assets/            # Optional: templates, images, fonts for output
```

Everything in a skill directory is a **shipped artifact**: `skill-standardizer`
sync copies the directory wholesale into the global roots
(`~/.agents/skills/<name>` and its mirrors). Anything that should not reach an
installed copy does not belong here — see Test Tiers.

### SKILL.md Frontmatter

- `name`: hyphen-case, max 64 chars (must match directory name).
- `description`: max 1024 chars, no angle brackets. Acts as the trigger — determines when the agent uses the skill.
- `version`: explicit per-skill SemVer release, no leading `v`.
- `skill-type`: `workflow` or `reference`; required by the strict catalog gate.
- Optional fields: `license`, `allowed-tools`, `metadata`, `compatibility`.
- Optional dojo extension: `triggers` — a list of literal trigger phrases that should route to the skill. Machine-checkable by the trigger evals (see `skill-contract-v1.md`). Skills without `triggers` are unaffected.

### Progressive Disclosure

Context loading follows three tiers:

1. **Always loaded**: Metadata from `skills.json` (~100 words per skill).
2. **On trigger**: Full `SKILL.md` body (<5k words).
3. **On demand**: Bundled resources (references, assets) as needed.

## Hook Pipeline

Hooks run at defined lifecycle events and are configured in `.claude/settings.json`. Only Claude Code runs them: Codex reads hooks from its own `hooks.json`, which this repository does not ship.

| Hook | Event | Purpose |
|------|-------|---------|
| `session-start-skill-catalog.sh` | SessionStart | Injects skill catalog, recent git log, and AGENTS.md pointer |
| `pre-tool-use-shell-safety.sh` | PreToolUse (Bash) | Warns, never blocks, on seven shell shapes that fail silently rather than loudly: `for x in $VAR` (zsh does not word-split, so the loop runs once and reports a clean zero), `rg -r`/`-rn` (that is `--replace`, not recursive), a multi-word quoted loop item used unquoted as argv, assignment to zsh's reserved `path`/`cdpath`/`fpath`/`manpath`, an unquoted `--include=*.ts`-style glob (zsh skips that command with `no matches found` while the rest of a chain runs), `$name:` followed by a letter (a zsh modifier, so `git show $rev:tests/x` asks for `<rev>ests/x`), and, on macOS only, `\s`/`\w`/`\d`/`\b` in a `git grep -E` pattern (accepted, matches nothing). Single-quoted text is ignored, since it is never expanded. Fails open at every step. Wired at **user scope** rather than project scope, since the traps are not repo-specific |
| `session-start-skill-drift.sh` | SessionStart | Notes once when installed global skill copies diverged from canonical (`CONTENT_DRIFT`). Informational, never blocks; debounced via `hooks/skill_drift_state.py` so it speaks only when the drifted set changes |
| `session-start-harness-drift.sh` | SessionStart | Notes when the *harness's* effective skill listing moved — build or model change, a moved or newly underivable ceiling, clipping starting or stopping, entry-set changes, charged demand moving under stable membership. Sibling to the above: that one watches our installed copies, this one watches what the harness charges for them. Informational, never blocks; silent on clean and cannot-evaluate, debounced by the baseline `--update` writes |
| `pre-tool-use-git-push-protected-branch.sh` | PreToolUse (Bash) | Blocks pushes to protected branches unless an explicit override token is present |
| `pre-tool-use-validate-skill.sh` | PreToolUse (Write/Edit) | Validates SKILL.md frontmatter; blocks on failure |
| `post-tool-use-regen-manifest.sh` | PostToolUse (Write/Edit) | On SKILL.md or `skills/_fragments/*` edits, expands opt-in fragment composition, regenerates `skills.json`, then rebuilds the catalog |
| `post-tool-use-validate-spec.sh` | PostToolUse (Write/Edit) | Checks metadata, non-empty content, and duplicate explicit criterion definitions in `docs/specs/*-spec.md`; body layout and acceptance quality belong to agent review |
| `post-tool-use-validate-plan.sh` | PostToolUse (Write/Edit) | Checks metadata and optional explicit spec/task/file references in `docs/plans/*-plan.md`; a ready high-risk plan requires its explicitly linked spec to be high-risk and ready |
| `post-tool-use-validate-doc.sh` | (shared body) | Called by the spec and plan hooks; resolves the edited file to a repository-relative path, so absolute and relative `file_path` values both match |
| `stop-hook-skill-structure.sh` | Stop | Validates modified skill directories have valid SKILL.md and release-version bumps |
| `stop-hook-session-retro.sh` | Stop | Non-blocking reminder to capture still-missing consequential knowledge only when authorized; skips already-captured or unnecessary updates |

## Manifest System

`scripts/generate_skills_manifest.py` walks `skills/*/SKILL.md`, extracts YAML frontmatter, and writes `skills.json` with a manifest schema version and a skills array. The top-level manifest `version` describes the JSON schema. Each skill entry also carries its own `version` from SKILL.md frontmatter, which describes that skill's release. The manifest is auto-regenerated by the post-tool-use hook whenever a SKILL.md is edited. Optional fields (`license`, `allowed-tools`, `triggers`) are included when present.

## Generation Pipeline

SKILL.md frontmatter is the single source of truth; deterministic, idempotent generators derive artifacts from it, each with a `--check` mode that fails on drift:

- `scripts/gen_skill_docs.py` — **opt-in** shared-fragment composition. Expands declared includes into SKILL.md between `<!-- AUTO-GENERATED -->` markers. Bare names resolve to `skills/_fragments/<name>.md`; namespaced `rules/<name>` includes resolve to the `rules/` tier. Skills that declare no include are left untouched.
- `scripts/gen_harness_adapters.py` — generates Codex sidecars for the full canonical catalog; CI checks them against frontmatter. Separately, `config/project-skills.json` selects project additions for `.agents/skills`, `.claude/skills`, and generated `.claude/commands` wrappers. Local links are gitignored and regenerated per clone. Legacy catalog links are retired; unexpected local content is reported and preserved.
- `scripts/gen_catalog.py` — renders a self-contained, searchable `docs/catalog/index.html` from `skills.json`. Because the catalog is derived entirely from the manifest, `scripts/generate_skills_manifest.py` refreshes it in the same run (pass `--no-catalog` to skip, `--catalog <path>` to retarget), so a manual manifest regen can't leave it stale; the post-tool-use hook relies on that cascade rather than a separate call. CI runs `gen_catalog.py --check`.

## Validation Pipeline

`skills/skill-creator/scripts/quick_validate.py` checks:

- SKILL.md exists.
- Valid YAML frontmatter.
- Required fields: `name`, `description`.
- Required release field: `version` as SemVer, without a leading `v`.
- Name: hyphen-case, max 64 chars, no leading/trailing/consecutive hyphens.
- Description: no angle brackets, max 1024 chars.
- Only allowed frontmatter properties.

`skills/skill-evals/scripts/validate_skill_contract.py` adds strict catalog
identity/type gates and opt-in advisory prose heuristics. It does not gate on heading
names, trigger phrases, or length, and does not establish behavioral quality.

`skills/skill-evals/scripts/check_skill_versions.py` compares changed skill files against a git base ref. Release-relevant skill edits require a strictly greater version than the base SKILL.md and a matching `CHANGELOG.md` entry with a dated version heading and at least one nonempty bullet. The initial migration from unversioned skills is allowed without reconstructing historical changelogs.

Uses a polyglot shebang — works with both `python` and `python3`.

`scripts/check_links.py` fails on references that point at something which no longer
exists: relative markdown links that do not resolve, heading fragments (`foo.md#usage`
or same-file `#usage`) that name no anchor in the local Markdown target, `skills/<name>/`
paths naming a skill that is gone, and `## Sibling skills` entries naming a retired
skill. The checker's module docstring defines the supported anchor contract and the
cases it skips rather than guesses. Added
2026-07-31 after two cleanups each left stale pointers behind — a retirement left
sibling sections across sixteen files, and a reference cut left three separate indexes
listing deleted files. Fenced code blocks, `assets/` templates, URLs, and documented
placeholders (`my-skill`) are excluded, so it fires only on unambiguous targets. Dated
artifacts under `docs/plans/`, `docs/specs/`, `docs/design/`, `docs/research/` and
`replay-results-*.md` are not scanned: they record what was true when written.

### Workflow consultation and artifacts

Skills support the requested task without expanding its scope. Consult relevant
sibling guidance without recursively activating its workflow or deliverables.
The composition rule in `rules/skill-authoring.md` is carried in the revised
brainstorming/spec/plan/API/CLI/diagnosis skills themselves for installation.
Harness-level loading requirements still apply; the rule governs what work a
consultation requires, not whether a higher-priority instruction may be skipped.

Brainstorming defaults to conversational synthesis. Specs and plans are saved
when requested, project-required, or useful for coordination, and reuse accepted
contracts and fresh evidence. High-risk work can reuse a sufficient accepted
contract without creating a separate spec. Linked drafts may develop together.
Validators check mechanical integrity; agents review the outcome, feasibility,
and relevant risks. Templates, body layout, and handoff sections are optional.

### Pre-execution artifact metadata

New brainstorming design summaries, specs, and plans declare `author:` with the
producing agent's most specific available model or harness identifier (for
example, `gpt-5.6-sol`). The value attributes the document author, not the user
or a later reviewer. Current-schema spec/plan validation rejects a missing or
unresolved author; legacy artifacts remain valid without retroactive attribution.

New `write-spec` and `write-plan` artifacts declare `risk_profile: routine|high`
and `readiness: draft|ready` separately from delivery `status`. Missing fields on
legacy artifacts default to routine/draft. Risk selects relevant authority,
recovery, compatibility, and evidence concerns for review; it does not prescribe
sections or critique labels. Before readiness or dependent execution, every
drafted spec or plan completes a fresh independent review, resolves material
blockers, and receives reviewer verification of substantive fixes. Unrelated
investigation and drafting can continue. Material revisions require another
fresh review; trivial editorial updates do not. Readiness records this review
gate separately from operational approval and runtime evidence.
The exact metadata and optional reference checks are documented in
[Operations](OPERATIONS.md#validate-a-spec-or-plan).

## Test Tiers

Two tiers, split by what they test and whether they ship:

| Tier | Tests | Lives in | Ships to globals? | Runner |
| --- | --- | --- | --- | --- |
| `evals/` | The skill **as a prompt** — does it trigger on the right inputs, does it behave | `skills/<name>/evals/` | Yes | `run_trigger_evals.py`, `behavioral_evals.py` |
| `tests/` | The skill **as code** — do its scripts work | `tests/test_<script>.py` | No | `pytest tests/ -q` |

Historical cost comparisons pair captures with source frontmatter pinned to the
capture-era commit, not current skill descriptions. The fixture records the
source commit and capture digest so wording revisions cannot silently change
the historical input.

**Behavior ships; code tests do not.** An installed skill needs its evals — they
describe the skill itself. It does not need its unit tests: nothing in a global
install invokes them, and a skill's scripts are consumed there as a release, not
re-verified.

So a skill's Python script is tested centrally from `tests/`, loaded with
`importlib.util.spec_from_file_location` against a `REPO_ROOT`-relative path —
see `tests/test_bump_skill_version.py`, which covers a script owned by
`skills/skill-evals/`. The skill directory stays free of test code.

The skill-standardizer suite in `tests/test_skill_standardizer_suite.py` uses
temporary skill roots and pytest's `monkeypatch` fixture to restore the working
directory and harness-home variables after each test.

## Directory Map

```text
skills/                   # skill directories (each with SKILL.md); skills.json is the inventory source of truth
skills/_fragments/        # Shared include fragments for opt-in SKILL.md composition
rules/                    # Standing always-follow conventions (composable via rules/<name> includes)
hooks/                    # lifecycle hook scripts (bash)
scripts/                  # Manifest generation + generation pipeline (Python)
scripts/profiles/         # Distribution-profile library: rollout observation (rollout_codex.py — what the harness actually SENT, the authoritative surface), live listing probes as cross-checks, resolution + identity, budget policies with saturation-derived limits, observation, evidence (read-only; see docs/specs/2026-07-27-distribution-profiles-spec.md)
profiles/                 # Reviewed profile data: core + capability overlays + full, harness equivalences, and per-harness budget policies under profiles/policies/
tests/                    # pytest suite for scripts/, hooks/, and skill-owned scripts (see Test Tiers); flat, one test file per script, plus tests/fixtures/
.agents/ .claude/         # Selected per-skill links in skills/; selected command links in .claude/commands/
config/project-skills.json # Owns project additions and the retired .agent/skills root
spec/                     # Agent skills specification (upstream)
docs/catalog/             # Generated browseable skill catalog (index.html) from skills.json
docs/design/              # Brainstorm design summaries (brainstorming output — WHAT, chosen direction)
docs/specs/               # Contracts (write-spec output — WHAT must be true, falsifiable target)
docs/plans/               # Implementation plans (write-plan output — HOW, task sequencing)
docs/research/            # External comparisons and research notes
docs/downloads/           # Pre-packaged .skill files
docs/archive/             # Historical analysis
docs/project/             # Vision, future-only backlog, and collaboration policy
```

## Development CLI

Configured Python hooks run through `hooks/run-python.sh`, which selects
the checkout's installed `.venv` without syncing dependencies.

`uv run --locked bin/dojo` delegates to the Typer CLI in `scripts/dojo_cli.py` for focused packaging checks and
Codex catalog inspection. It reuses skill-owned validators, the link checker,
standardizer fingerprint primitives, generators in check mode, and the existing
harness probe. Existing CI/script entry points remain authoritative and usable;
this layer owns selection and evidence presentation, not duplicate validation
rules. [Operations](OPERATIONS.md#dojo-development-cli) defines its interface.
