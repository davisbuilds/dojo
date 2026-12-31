# Operations

## Using a skill

The default consumer path is [agent-led setup](../../README.md#start-with-your-agent):
the coding agent helps choose a skill for the current task, installs its complete
bundle, checks discovery, and explains how to use it. The instructions below are
for that agent or anyone who prefers manual installation.

The GitHub installer needs Python 3.11+ and uses only its standard library; it
does not require `uv sync`, the development CLI, or Dojo's hooks. Run it from a
Dojo checkout:

```bash
python3 skills/skill-installer/scripts/install-skill-from-github.py \
  --agent codex --repo davisbuilds/dojo --path skills/local-review
```

Use `--agent claude` for Claude Code. Defaults are `~/.codex/skills` and
`~/.claude/skills`, overridden by `CODEX_HOME` and `CLAUDE_HOME` respectively
(the installer appends `/skills`). `--dest /absolute/path/to/skills` overrides
the destination root; choose one your harness discovers. The command prints
`Installed local-review to <destination>/local-review` on success.

The source is GitHub, even when run from a locally edited checkout. It defaults
to `main`; use `--ref <tag-or-commit>` with `--method download` for a pinned
archive. `--help` lists options. The default download can fall back to Git for
some HTTP failures; `--method download` limits it to the archive path. Public
Dojo downloads need no API key. Existing `GITHUB_TOKEN` / `GH_TOKEN` environment
variables are used by the downloader if present.

The complete selected directory is copied, including references and scripts.
It is a snapshot, not a live link or an automatic update subscription. An existing
destination causes an error; the installer does not merge or upgrade it. Compare
and preserve any local edits before deliberately replacing an installed copy.
For uninstalling a manually installed skill, remove only its directory at the
reported destination, then start a fresh session. If another tool manages that
copy, use that tool's update/removal procedure.

### Migrating from `create-cli` to `cli-design`

Use `$cli-design` in saved prompts and `skills/cli-design` in install paths.
For installations managed by the standardizer, preview the migration from the
updated Dojo checkout:

```bash
python3 skills/skill-standardizer/scripts/sync.py --only-existing --skill cli-design
```

Review the targets, then repeat with `--apply` and re-run the preview. If it
shows links to normalize, apply that plan and verify the next preview has no
actions. If you also have `api-design` or `brainstorming` installed, include
them with repeated `--skill` flags to refresh their pointers to `cli-design`.
For a manual installation, install the new bundle alongside the old
one, preserve local edits, and remove the old copy once the new one works.
Check discovery in a fresh session. The `engineering` profile selects the new
name automatically.

### Skill troubleshooting

| Symptom | What to check |
| --- | --- |
| `Destination already exists` | Inspect the named directory first; an existing installation may already be usable. Compare its `SKILL.md` version and bundle before replacing it. |
| The agent cannot find the skill | Check the printed destination and your harness's configured skill roots, then start a fresh session and name the skill explicitly. Installing into a directory does not prove discovery. |
| The agent sees an old or unexpected copy | Check for another copy with the same name and confirm which path the session actually loads. For Codex, use the diagnostic below. |
| `dojo` says its environment is unavailable | The optional CLI needs `uv sync --locked` in the checkout holding its executable. This is separate from installing a skill. |
| A skill needs an unavailable tool or service | Read that skill's dependencies and setup instructions; install or configure only what the task needs. |

With the [development environment](#setup) prepared, diagnose Codex exposure
from the Dojo checkout, substituting your target project's absolute path:

```bash
uv run --locked bin/dojo inspect local-review --harness codex --cwd /absolute/path/to/project
```

This compares candidate copies with this checkout and probes a fresh Codex prompt
catalog. It may find content drift when an installation intentionally follows a
different revision. It does not inspect an existing session's state or prove body
loading. A disabled, unavailable, or clipped probe is a limitation, not proof of
absence. See [CLI scope and exit codes](#dojo-development-cli) for interpretation.
Claude Code and other harnesses require their own discovery/session diagnostics.

### Optional skill dependencies

These are separate from repository development dependencies. Each skill owns
its setup instructions and any service-access requirements.

| Skill | Extra packages or tools | Env vars |
| --- | --- | --- |
| [atlas-imagen](../../skills/atlas-imagen/SKILL.md) | None (Python standard library only) | `ATLASCLOUD_API_KEY` |
| [gpt-imagen](../../skills/gpt-imagen/SKILL.md) | `openai>=1.0.0`, `Pillow>=10.0.0` | `OPENAI_API_KEY` |
| [gemini-imagen](../../skills/gemini-imagen/SKILL.md) | `google-genai>=1.0.0`, `Pillow>=10.0.0` | `GEMINI_API_KEY` |
| [design-md](../../skills/design-md/SKILL.md) | `npx` on PATH; pulls `@google/design.md@0.4.0` on first invocation | — |

## Setup

This section prepares a checkout for developing Dojo or running its optional CLI.
For installation into a coding agent, use [Using a skill](#using-a-skill).

### System Dependencies

The hooks require these tools (ship with most systems):

```bash
git jq python3 sed grep
```

### Python Dependencies

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) 0.9.17 or later (the 7-day `exclude-newer` release quarantine needs it), then:

```bash
uv sync --locked
uv run --locked pytest
```

`pyproject.toml` owns dependencies; `uv.lock` pins the resolved versions and
hashes. `.python-version` selects Python 3.12 for development and CI; supported
Python starts at 3.11. Runtime dependencies are PyYAML, Typer, and Rich. The default
dev group adds pytest; `uv sync --locked --no-dev` omits it. Optional per-skill
packages remain documented under [optional skill dependencies](#optional-skill-dependencies) and in their skills.

Use `uv add` / `uv add --dev`, or edit the manifest and run `uv lock`, then commit
both manifest and lockfile. CI uses `uv sync --locked`, which fails on drift.
The project is not packaged for distribution; its metadata version is independent
of per-skill releases.

The commands below can run through `uv run --locked`, or after `source .venv/bin/activate`.
Configured Python hooks use `hooks/run-python.sh` to select this checkout's
`.venv` regardless of the harness's inherited PATH. This hook helper performs no
installation or network access; missing setup produces stderr and exit 1 from
`hooks/run-python.sh`. The separate `dojo` CLI launcher uses exit 2 for missing
setup, as described below. Bare `pytest` selects `tests/` through `pyproject.toml`.

## Dojo development CLI

From the repository checkout:

```bash
uv run --locked bin/dojo --help
uv run --locked bin/dojo check skill-creator --base origin/main --json
uv run --locked bin/dojo check skills/skill-creator --base origin/main --repo-checks
uv run --locked bin/dojo inspect skill-creator --harness codex --cwd . --json
```

For a short command from any directory, run this once from the intended checkout
with `~/.local/bin` on PATH:

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/bin/dojo" "$HOME/.local/bin/dojo"
dojo -h
dojo --version
dojo list research
dojo info --json
```

The launcher resolves symlinks to locate its checkout and selects that checkout's
installed `.venv`. It preserves the caller's working directory and arguments;
there is no automatic sync, download, or shell alias. `uv sync --locked` prepares
or refreshes the environment explicitly. A missing environment reports a setup
error to stderr with exit 2, before command parsing or JSON output.

The checkout holding the executable supplies the validator implementation and
default canonical repository. `--repo <trusted-checkout>` changes the target
repository; `inspect --cwd <directory>` independently selects the Codex invocation
context. For development in another worktree, call its `bin/dojo` directly after
running `uv sync --locked` there. Keep the global link pointed at your main
checkout so deleting a worktree cannot strand it.

`-h` / `--help` works at the root and for every subcommand. Root `-v` / `--version`
prints the CLI version from the executable checkout's `pyproject.toml` and exits
without a check or harness probe. This version is separate from individual skills;
use `info` for the Git revision and dirty state of unreleased checkout changes.

`list [query]` reads `skills.json` from the CLI checkout or `--repo`. Search is a
case-insensitive literal substring of skill names and descriptions. Results include
names, versions, descriptions, and source paths; no match is a successful empty
result. A missing or malformed manifest exits 2 rather than reporting an empty
catalog. It does not regenerate the manifest, verify freshness, or inspect harness
exposure. Use `check --repo-checks` for generated-file consistency and `inspect`
for exposure evidence.

`info` identifies the running CLI's version, checkout, Git revision/dirty state,
Python interpreter/environment, and installed core dependency versions. It does
not select another target repository or query harnesses. `list` and `info` support
`--json` with `schema_version: 1`, `command`, `status`, and `observed_at`, followed
by command-specific fields. Failures include `error` and exit 2; successful reads
exit 0. Their output is inventory, not a validation verdict.

`check` reuses the existing strict metadata validator and conservative Markdown
link checker for the selected skill. `--base` adds the existing release check,
filtered to that skill; it includes tracked and untracked changes. Omitting it
reports release checking as skipped. `--repo-checks` adds repository-wide manifest,
composed-doc, adapter-sidecar, and catalog checks. These may report unrelated
repository drift, and are labeled with repository scope. Checks never run a
skill's bundled scripts or replace the full repository test/CI suite.

`inspect` inventories candidate copies and fingerprints, reports matching
`skills.config` declarations and Dojo profile equivalences, and invokes the
existing Codex prompt-input probe. It checks target exposure count and the exposed
bundle's content against canonical. Probe origin classification uses the selected
repository's catalog even when the CLI comes from another checkout. Missing/duplicate exposure, divergent exposed
content, and a profile suppression contrary to observed Dojo exposure are findings.
If the probe is unavailable or clipped such that absence cannot be established,
it reports incomplete evidence. Configuration rows are declarations, not a full
precedence trace. A fresh prompt rendering does not establish actual body loading
or the state of an existing desktop session. Only Codex is supported in this pilot.

Both commands are read-only with respect to project content, installations, and
configuration. Harness diagnostics can use their normal caches. `--repo-checks`
executes scripts from the explicitly selected checkout: use trusted checkouts.
There are no automatic repairs, model turns, synchronization, or paid evaluations.
`--timeout` bounds each external check (60 seconds by default); on Unix, timed-out
checks and their descendants are terminated.

For `check` and `inspect`, JSON schema version 1 contains `command`, `target`, `status`, `observed_at`,
`evidence`, `checks`, and `limitations`. Each check has an `id`, `status`, `scope`,
`source`, and tool-specific `details`. Evidence identifies both tool and target
checkouts, dirty state, the selected bundle fingerprint, and the resolved Git base
or harness observation when applicable. The fingerprint includes hidden files,
entry types and executable masks, with standardizer-generated-cache exclusions;
it does not seal every repository dependency. Inputs changing during a target
check produce unavailable evidence rather than a stable-revision claim.

Exit codes: **0** requested checks completed without findings; **1** findings;
**2** invalid input or unavailable/incomplete evidence. Unavailable takes precedence
when both occur. Optional skipped checks are visible and do not imply coverage.
Typer handles command parsing and help. Argument syntax errors use stderr/exit 2;
parsed requests emit one JSON object with `--json`, including execution errors.
Rich renders a status table with evidence and limits for humans, respecting
`NO_COLOR` and non-TTY output. JSON bypasses Rich and contains no terminal styling.
No aggregate skill-quality or trust score is produced.

### Verify repository checks and recovery

After `uv sync --locked`, run the following from the checkout whose CLI you
intend to test. A target skill is required even with `--repo-checks`:

| Behavior | Entry point | Expected observation |
| --- | --- | --- |
| Healthy generated state | `uv run --locked bin/dojo check skill-creator --repo-checks --json` | Exit 0; repository-scoped `manifest`, `composed-docs`, `adapters`, and `catalog` checks pass. |
| Manifest drift and recovery | `uv run --locked pytest tests/test_dojo_cli.py -k repo_checks_detect_manifest_drift -q` | An isolated two-skill repository passes, then its edited manifest produces exit 1 with manifest and catalog findings. Regenerating the manifest restores exit 0 and the original generated bytes. |
| Missing repository tools | `uv run --locked pytest tests/test_dojo_cli.py -k missing_repository_tools -q` | The fixture reports unavailable repository checks and exit 2, rather than claiming a clean result. |

The [CLI tests](../../tests/test_dojo_cli.py) invoke `bin/dojo` against disposable
Git fixtures using the real copied generators and locked checkout environment.
They assert that check mode preserves generated and skill content. Adapter
setup uses `--skip-symlinks`; these cases do not install skills, invoke Codex,
exercise opted-in composition, or verify harness links. Run `scripts/check`
for the full repository gate.

To retain a run's evidence outside its disposable fixtures:

```bash
(
set -eu
evidence=$(mktemp -d "${TMPDIR:-/tmp}/dojo-repo-checks.XXXXXX")
uv run --locked bin/dojo info --json > "$evidence/identity.json"
uv run --locked python -c 'import sys; print(sys.version)' > "$evidence/python.txt"
if uv run --locked pytest tests/test_dojo_cli.py -k 'repo_checks_detect_manifest_drift or missing_repository_tools' -q --basetemp "$evidence/fixtures" > "$evidence/pytest.log" 2>&1; then
    result=0
else
    result=$?
fi
printf '%s\n' "$result" > "$evidence/pytest.exit"
rm -rf "$evidence/fixtures"
cat "$evidence/pytest.log"
printf 'pytest exit: %s; evidence: %s\n' "$result" "$evidence"
exit "$result"
)
```

For actual manifest findings, inspect the selected checkout's changes, use
[manifest regeneration](#regenerate-manifest), and rerun the same `check` command.
That write path refreshes the catalog too; check mode never repairs either file.

The development CLI brings existing checks and evidence into one interface.
The first Codex creator inspection surfaced a mismatch between declared profile
suppression and observed exposure. The equivalence was later corrected.
[The Backlog](../project/BACKLOG.md#observe-the-bounded-cli-pilot-before-expanding-its-scope)
tracks whether fresh agents can use the evidence correctly during ordinary work.

## CLI and tooling releases

`pyproject.toml` owns the CLI/tooling version. Release Please updates it together
with the root `dojo` entry in `uv.lock`, `.release-please-manifest.json`, and the
[root changelog](../../CHANGELOG.md). Tags are `dojo-cli-vX.Y.Z`. Skill frontmatter
versions and per-skill changelogs remain independent; no registry publication or
automatic update of installed checkouts is configured.

Retained Conventional Commits express tooling compatibility: `fix`, `perf`, and
`revert` request a patch; `feat` requests a minor; `!` or `BREAKING CHANGE:` requests
a breaking release. Before 1.0, breaking changes bump the minor too; 1.0 is a
separate deliberate decision. Other types stay out of generated notes unless
marked breaking. Review the changelog entries and the release PR body for consumer
meaning and migration instructions before merging the release PR.

Release notes come from the `## Release note` section of each merged pull request,
not from commit subjects. After Release Please updates its PR, a job with read-only
permissions builds the notes with `scripts/release_notes.py`. A second job, which runs
no repository code, saves them to `CHANGELOG.md` and the release PR body. A change with
no usable note is published as its commit subject and listed above the published notes
for review.

Every `main` push rebuilds the notes, so do not edit them in the release PR. Edit the
source pull request's section and rerun the latest Release Please run. The `Release
note` check on each PR requires a section that fits its commits and title, because the
merge commit carries the title to Release Please. Try it locally with
`python3 scripts/release_notes.py check --title TITLE --body-file FILE origin/main`.
The script and its test, `python3 scripts/test_release_notes.py`, are shared unchanged
with other repositories, so change every copy together.

Use `docs(<skill>): ...` for skill instruction changes, even when the skill's
own version requires a major bump. Reserve breaking trailers for tooling; record
skill compatibility in its owning changelog. This applies to PR titles/bodies as
well as commits, since merge messages reach Release Please. Keep mixed prose and
tooling changes in coherent commits. Code fixes in shared skill scripts can use
`fix` normally: excluding all of `skills/` would hide validators used by the CLI.
The root release stream relies on commit classification, not path filtering.

CI classifies retained commit subjects and rejects release requests whose changes
are entirely Markdown, the generated catalog, or `skills.json`. It checks PR
messages before merge and merge messages afterward. This guard catches a common
mistake; it cannot infer compatibility intent or classify every generated asset.
Main checks the full unreleased history so a later valid push cannot conceal an
earlier unclassified commit. To run the checks locally:

```bash
uv run --locked python scripts/check_commit_subjects.py origin/main HEAD
uv run --locked python scripts/check_commit_subjects.py --unreleased HEAD
```

The bootstrap is commit `86daebd07dbfe531addce02caae6b1f625b447b8`, immediately
before the first CLI implementation. `0.1.0` is an unpublished metadata baseline,
not a fabricated historical tag. The first feature release is expected to be
`0.2.0`; its notes include the pilot's actual history. Subsequent runs use real
releases. Keep the bootstrap available for conservative commit checks between a
release PR merge and creation of its matching tag.

The [release workflow](../../.github/workflows/release-please.yml) runs after a
successful same-repository main-push **Skill Contract Strict Set** workflow. CI
runs on every PR/main push so path filters cannot strand a release. The writer
checks that main still matches the tested SHA and serializes release mutations. Its
jobs that hold the App token execute no checked-out code or CI artifacts. This preflight is not a lock against
later pushes. Merging a release PR authorizes its tag and GitHub Release after CI;
it does not publish to PyPI or install anything on a workstation.

Activation requires a GitHub App installation restricted to this repository, the
Actions variable `RELEASE_APP_CLIENT_ID`, and secret `RELEASE_APP_PRIVATE_KEY`.
The workflow requests a repository-scoped token with Contents, Issues, and Pull
requests write permissions. Store the private key through secret input, never in
source or command arguments. An App token lets generated release PRs run CI.
For a stalled release, inspect the main CI/release run, tested SHA, App repository
access, and these input names; do not create a manual tag to bypass a failed gate.
Verify the generated version/lockfile diff and automatically started PR CI before
calling activation complete.

## Skill Management Commands

### Create a new skill

```bash
python skills/skill-creator/scripts/init_skill.py <skill-name> --path ./ \
  --resources scripts,references --examples
```

### Validate a skill

```bash
python skills/skill-creator/scripts/quick_validate.py <path/to/skill-folder>
```

### Validate a spec or plan

Brainstorming, specification, and planning are independently useful workflows,
not a mandatory pipeline. Reuse accepted tickets, conversations, and documents.
Save an artifact when requested, project-required, or useful for coordination;
consultation alone requires no file. Specs state accepted outcomes and plans
coordinate execution; their body structure is chosen for the work. Both have
mechanical validators and on-write hooks:

```bash
python3 skills/write-spec/scripts/validate_spec.py docs/specs/<file>-spec.md
python3 skills/write-plan/scripts/validate_plan.py docs/plans/<file>-plan.md
```

Both accept flat scalar frontmatter and require a real ISO `date`, kebab-case `topic`, matching
`stage`, non-empty delivery `status`, and a non-empty body. `source` is optional.
Add `--strict-filename` to enforce the `-spec.md` / `-plan.md` suffix (the hooks do).
Templates, headings, tables, task fields, IDs, and critique markers are optional;
validators do not infer acceptance quality or readiness from prose.

New artifacts declare `risk_profile: routine|high` and
`readiness: draft|ready`; legacy artifacts default to routine/draft. These enum
values are checked when present. High-risk work retains substantive authority,
recovery, compatibility, and evidence review. A separate spec is optional. When
a plan explicitly links `spec:` frontmatter, that path must be safe and resolve
to readable Markdown with scalar frontmatter and content. The linked check
rejects an explicit wrong stage, invalid risk/readiness, and duplicate criterion
IDs; it tolerates omitted legacy stage and does not rerun the standalone spec
metadata gate. Drafts may develop together; a ready high-risk plan requires its
linked spec to be high-risk and ready.

Optional structured references are checked when used: `SC-NN` and
`EV-{NEG,REC,CON,LEG}-NN` definitions in specs must be unique. Numbered `Task N:`
headings must be unique and task references in their `**Dependencies**` must
exist; sequencing and cycles remain review concerns. Initial comma-separated
backticked paths in `- Modify:` entries under `**Files**` must exist within the
repo. In optional `Traceability` tables, first-cell criterion IDs resolve against
an explicitly linked spec and second-cell `Task N` references resolve against
the plan. Ordinary prose and fenced examples are not declarations. Plan paths resolve from the target
plan's Git root; pass `--repo-root <path>` for relocated artifacts, or invoke from
the target root outside Git. These narrow checks do not validate every Markdown
link or arbitrary prose reference.

After drafting a routine or high-risk spec or plan, launch a fresh independent
review agent with the artifact, accepted requirements, source, and evidence in
fresh context. Before readiness or dependent execution, complete review, resolve
material blockers, and have the reviewer verify substantive fixes. Unrelated
investigation and drafting can continue. Material revisions, including changes
to acceptance or proof, require another fresh review; trivial editorial updates
and reuse of unchanged, already reviewed artifacts do not restart review.

Review agents assess whether the artifact can achieve its outcome and expose
plausible failures. Blocking findings name a concrete failure, missing decision,
or inadequate proof and its consequence. Passing lint or review grants neither
operational approval nor evidence of behavior that has not been exercised.

Every newly authored design summary, spec, or plan also declares `author:` with
the producing agent's most specific available model or harness identifier (for
example, `gpt-5.6-sol`); the literal `<agent>` template placeholder must be
resolved. Spec/plan validators enforce this for current-schema artifacts while
continuing to accept legacy documents without fabricated attribution.

### Package a skill for distribution

```bash
python skills/skill-creator/scripts/package_skill.py <path/to/skill-folder> [output-directory]
```

### Generate OpenAI metadata (optional)

```bash
python skills/skill-creator/scripts/generate_openai_yaml.py <path/to/skill-folder>
```

### Regenerate manifest

```bash
python scripts/generate_skills_manifest.py          # write manifest + refresh catalog
python scripts/generate_skills_manifest.py --check  # verify manifest drift (CI)
```

The top-level `skills.json` `version` is the manifest schema version. Each skill entry also includes the per-skill release `version` declared in SKILL.md frontmatter.

The write path also refreshes the browseable catalog (`docs/catalog/index.html`), which is derived entirely from `skills.json`, so the two never drift after a manual regen. Pass `--no-catalog` to skip it, or `--catalog <path>` to target a different file; `gen_catalog.py --check` remains the catalog's own CI drift gate.

### Check skill release versions

Compares release-relevant skill changes made since the merge base with a git base, so a checkout that is only behind `origin/main` passes. Each changed skill's version is compared with its version at that merge base. After the one-time unversioned baseline, changed skill contents require a strictly greater SemVer value and a matching `CHANGELOG.md` entry. Give that entry a `## <version> - YYYY-MM-DD` heading with a valid calendar date and at least one nonempty bullet under it.

```bash
python3 skills/skill-evals/scripts/check_skill_versions.py --base origin/main
```

Use `DOJO_VERSION_CHECK_BASE=<ref>` to point the stop hook at a different comparison base when working from a non-main integration branch.

Not release-relevant (changing these alone needs no bump): `CHANGELOG.md`, the generated `agents/openai.yaml` sidecar, `__pycache__`/`.pytest_cache` and `.pyc`/`.pyo` artifacts, and the historical observation files `references/postmortems.md` and `references/executor-profiles.md`. The existing version-check exemption for those two files remains; it does not authorize runtime writes. Research runs keep new observations with their run, and promotion into canonical references is intentional authoring. Changes to workflow instructions still require the normal release bump.

### Bump a skill version

Performs the two-file edit the version check requires — updates the `version` field in SKILL.md frontmatter and adds a matching `## <version> - <date>` heading (and bullet) to `CHANGELOG.md`, creating it if absent. When a changelog begins with an H1 title, the new entry follows that title; otherwise it is prepended. On a successful non-dry-run bump, it also **regenerates `skills.json` and refreshes `docs/catalog/index.html`** so a bump never leaves generated artifacts stale for CI's `--check` steps:

```bash
python3 skills/skill-evals/scripts/bump_skill_version.py skills/<name> patch   # or minor / major
python3 skills/skill-evals/scripts/bump_skill_version.py skills/<name> minor -m "What changed."
python3 skills/skill-evals/scripts/bump_skill_version.py skills/<name> --set 2.0.0   # explicit version
python3 skills/skill-evals/scripts/bump_skill_version.py skills/<name> patch --dry-run   # no writes
python3 skills/skill-evals/scripts/bump_skill_version.py skills/<name> patch --no-regen  # skip regen
```

Because the bump writes SKILL.md directly (the post-tool-use manifest hook does not see it), the regeneration is built in — so a normal bump touches up to four tracked files (SKILL.md, CHANGELOG.md, `skills.json`, `docs/catalog/index.html`). Pass `--no-regen` for batch bumps and run `scripts/generate_skills_manifest.py` once at the end instead of regenerating per bump. Regeneration no-ops with a printed reminder when the skill is bumped outside a dojo checkout (e.g. a global install, where the generator is absent).

Bumping resets lower parts and drops any prerelease (`1.2.0-rc.1` patch → `1.2.1`). It refuses a non-increasing `--set` and refuses to duplicate an existing changelog heading. `-m/--message` supplies the entry bullet (a placeholder is written otherwise).

### Compose opt-in shared fragments

Expands `<!-- INCLUDE: name -->` directives from `skills/_fragments/` into SKILL.md (skills with no directive are untouched):

```bash
python scripts/gen_skill_docs.py          # write
python scripts/gen_skill_docs.py --check  # verify no drift (CI)
```

Unclosed generated blocks, markers nested inside a generated block, and closing markers outside any block fail the run, naming the skill, marker and line, and leave that skill's file unwritten.

### Recover an earlier version of a skill

**Use git.** Every canonical version of every skill is in this repository's
history, and that is the answer in almost all cases:

```bash
git log --oneline -- skills/<name>              # what changed and when
git show <sha>:skills/<name>/SKILL.md           # read that version
git restore --source=<sha> skills/<name>        # bring it back
```

`sync.py --apply` stages replaced entries under `--backup-root` (default
`.skill-standardizer/backups/`, relative to the invocation directory and
gitignored here). Once replacement verification succeeds, exact Git-recoverable
copies and recorded symlinks are discarded. Unique or uncertain contents remain;
there is no age/count pruning. Small JSON records in `records/` preserve Git
coordinates and installation evidence. Failed applies keep available rollback
data; restoration is manual. See the standardizer's
[recovery policy](../../skills/skill-standardizer/references/policy.md#recovery-and-retention)
for what the proof covers.

Inspect old managed backups before removing recoverable entries:

```bash
python3 skills/skill-standardizer/scripts/cleanup_backups.py \
  --backup-root .skill-standardizer/backups --canonical-root skills
# Repeat with --apply to perform the inspected cleanup.
```

Other backup directories on these machines are **not** managed by this
repository and are left alone: `~/.agents/.skill-backups/` and
`~/.agents/.backups/` are ad-hoc, and `~/.claude/backups/` belongs to Claude
Code itself (its own `.claude.json` snapshots, nothing to do with skills).

### Regenerate harness adapters

Exposes only the project additions declared in `config/project-skills.json` through per-skill links in `.agents/skills` and `.claude/skills`. The default selection is `audit-skill` and `skill-evals`; other canonical skills remain readable from `skills/`, with general skills supplied by a separate user-global installation. This declaration is independent of the measurement profiles under `profiles/` and can be referenced by workspace deployment checks.

The generator migrates its exact legacy whole-catalog links and retires `.agent/skills`. It never owned `.codex/skills`, so that path is left untouched. It refuses to overwrite real content or foreign links. Move unexpected content aside deliberately before retrying. Run after cloning and after changing the selection or skill descriptions:

```bash
python scripts/gen_harness_adapters.py                      # write symlinks, .claude/commands links, and sidecars
python scripts/gen_harness_adapters.py --check              # verify all locally
python scripts/gen_harness_adapters.py --check --skip-symlinks  # verify committed sidecars only (CI)
```

Hand-curated sidecars (no `AUTO-GENERATED` marker) are preserved; for those, author with `skills/skill-creator/scripts/generate_openai_yaml.py`.

The same generator links only selected skills' `commands/*.md` into `.claude/commands/` (local-only, gitignored) so Claude Code exposes them as slash commands. It refuses when two skills' commands map to the same name (rename one), prunes managed symlinks whose source was removed or whose skill is no longer selected, and never touches a hand-authored file in `.claude/commands/`. Commands are governed by the symlink phase, so `--skip-symlinks` (CI) ignores them.

### Regenerate the skill catalog

Builds a self-contained, searchable `docs/catalog/index.html` from `skills.json`
(open it directly in a browser). The embedded data follows manifest order, with
each skill in its own block so Git can merge version bumps to different skills.

```bash
python scripts/gen_catalog.py          # write
python scripts/gen_catalog.py --check  # verify no drift (CI)
```

### Scan for AI-slop prose

Deterministic, high-precision linter for AI-slop tells in skill prose + core docs (complements the visual `design-critique` skill):

```bash
python scripts/slop_scan.py          # scan default set; exit 1 on hits (CI)
python scripts/slop_scan.py --list   # show the patterns
python scripts/slop_scan.py PATH...  # scan specific files
```

### Skill health report

Read-only aggregation of strict catalog contract status + declared-trigger routing
(reporting, not a gate; release-blocking metadata defects still appear as failures):

```bash
python scripts/skills_health.py         # human-readable
python scripts/skills_health.py --json  # machine-readable
```

The default run is network-free and unchanged. Opt-in runtime flags enrich the
report with per-skill trigger health from a running AgentMonitor instance
(the sibling local observability console) via `GET /api/v2/analytics/skills/health` —
invocation counts, never-fired status, and an experimental misfire rate:

```bash
python scripts/skills_health.py --runtime                 # fetch localhost:3141 (default endpoint)
python scripts/skills_health.py --agentmonitor-url URL    # custom endpoint (implies --runtime)
python scripts/skills_health.py --health-json FILE        # offline: read a saved health payload
python scripts/skills_health.py --findings --runtime      # paste-ready BACKLOG blocks for never-fired skills
```

Any runtime flag activates the runtime path; the default endpoint is
`http://127.0.0.1:3141/api/v2/analytics/skills/health`. The runtime section
ranks by the trustworthy signals — never-fired first, then a rarely-fired band,
then invocation volume ascending — while misfire is shown labeled experimental
and never drives rank. If AgentMonitor is unreachable or returns an unexpected
shape, the tool exits non-zero with a diagnostic and prints no partial report.
`--findings` only proposes maintainer-reviewable blocks; it writes nothing and
never invokes `skill-evals`.

### Behavioral trigger evals (opt-in, never in CI)

Asks a real local agent which skill it would pick for each declared trigger, then checks against the owner. Requires `DOJO_BEHAVIORAL_EVALS=1` and a local agent command (`DOJO_BEHAVIORAL_AGENT`, default `claude -p`; reads the prompt on stdin). Non-deterministic and may cost tokens, so it is gated off by default and not wired into CI:

```bash
DOJO_BEHAVIORAL_EVALS=1 python scripts/behavioral_evals.py
DOJO_BEHAVIORAL_EVALS=1 python scripts/behavioral_evals.py --json
```

### Run skill-standardizer regression tests

The repository regression suite includes the skill-standardizer tests. To run
them on their own from the checkout:

```bash
uv run --locked pytest tests/test_skill_standardizer_suite.py -q
```

### Measure what a session's skill listing actually costs

Both harnesses expose their model-visible listing deterministically, with no LLM
in the loop. This answers a question nothing else in the repo answers — what the
effective catalog costs *right now*, on this harness, in that harness's own
arithmetic.

```bash
# Codex: entries, origins, and utilisation against the 2%-of-window budget
.venv/bin/python scripts/profiles/probe_codex.py --cwd . [--json]

# Claude Code: `sent` is the listing count, `demand_chars` the untruncated figure
.venv/bin/python scripts/profiles/probe_claude.py --cwd . --model opus [--json]
```

Four things to know before trusting a number from these:

- **The Codex probe reads the `exec` surface. Use
  `scripts/profiles/rollout_codex.py` for an interactive session's catalog.**
  `codex debug prompt-input`
  does not load account-synced connector plugins that `codex-tui` loads. On
  2026-08-04 the same directory, model, and minute measured 41 entries at 76% via
  the probe and **110 entries at 246% with every description clipped to ≤77
  characters** in the actual TUI session. The budget is also wrong from the
  probe: interactive renders on build 0.146.0 saturate at **exactly 4,000
  tokens**, not the 5,440 that `codex debug models`' 272,000 window implies.
  **0.147.0 raised it again** — a 4,843-token render no longer saturates, so the
  limit there is only known to be `>= 4,843` until something clips.
  **The ceiling is a property of the CLI build** — 0.143.0/0.144.x saturate at
  5,440 (and at 7,440 for a 372,000-window model, both matching `2% × window`),
  and 0.145.0 changed it. Never pool samples across builds. And **the
  harness's shortening warning is not a fit signal** — Codex warned at 246% and
  stayed silent at 144% while still clipping 50 of 56 descriptions.

  Use `scripts/profiles/rollout_codex.py` to inspect authentic developer
  catalog records rather than choosing a file by modification time. A resumed
  chat can emit a newer catalog inside an older rollout. The reader supports
  plain `.jsonl` and `.jsonl.zst` inputs; compressed reads require the `zstd`
  executable on the caller's PATH. It never expands archives on disk.

  Full catalogs replace their own source's prior listing. Identifiable updates
  can be composed over a known base; unsupported or ambiguous updates remain
  unknown until a later full catalog establishes that source again. Compaction
  summaries and user-pasted catalogs are not new catalog evidence. A composed
  catalog's token figure estimates its current listing size; it cannot reveal
  the renderer's budget ceiling. Creation-time CLI versions do not establish
  the build that emitted a resumed catalog.

  A resumed catalog needs its following turn context to establish its working
  directory and model. An incomplete append remains unknown. Rollbacks
  invalidate reconstructed membership until a complete catalog establishes it
  again; the reader does not guess which earlier updates survived.

- **`demand` is computed from untruncated source, never from the rendered
  listing.** A harness that elides to fit produces output that always fits: a
  live capture rendered 8,046 characters against an 8,000 budget while true
  demand was 23,287. Anything calibrated on rendered output reports ~100% for a
  291% listing.
- **Claude Code's budget scales with the model's context window** — 8,000
  characters at 200k, 40,000 at 1M — so a figure is meaningless without the
  model. Pass `--model` deliberately.
- **The filesystem is not the listing — and neither is a different code path.** A
  skill can be installed and unlisted (`microsoft-foundry`, disabled) or bundled
  and unlisted (`review-agent`); neither costs anything. But the converse now has
  a live case too: `openai-templates` holds 20 skills worth 1,870 tokens (34% of
  budget) that appear in none of eleven captured sessions and are
  indistinguishable on disk from connectors that *do* list. Account-synced
  connectors are invisible to `codex plugin list` entirely, and are governed by a
  `<plugin>@openai-curated-remote` config key rather than the
  `<plugin>@openai-curated` key that CLI displays — so "disabled" there can be
  true and irrelevant at the same time.

The profile library under `scripts/profiles/` composes these into resolution,
budget assessment, observation, and a byte-identical evidence report. It is
read-only throughout — no command in it changes installed state. The individual
entrypoints are the interface; the unified `dojo profiles verify --all` wrapper
(Task 8) was **dropped** when the distribution-profiles contract closed at
shipped scope (spec revision 16) — it would only have wrapped a measurement the
audit repeatedly proved could be wrong, so it solved no problem the library
does not already expose.

**CI gate** — runs on every pull request touching `profiles/**`, `scripts/**`,
`skills/**`, `tests/**`, or the docs trees:

```bash
python3 scripts/profiles/ci_check.py
```

It validates definitions, resolves every declared composition, loads each budget
policy, refuses a policy declared deployable on a limit never checked against
behaviour, and scores `core+engineering` so a green run cannot mean it evaluated
nothing. It then **prints what it did not check**. That boundary is the point:
CI has no harness binary and no session rollouts, so it cannot observe an
effective catalog at all. Every failure this program actually hit — a ceiling
that moved three times in eight days, a locator convention that reversed between
builds, an account connector sync that refilled recovered headroom overnight —
is invisible from CI by construction.

**Machine-side drift check** — those failures need a machine with a harness on
it, so they are watched there instead:

```bash
python3 scripts/profiles/drift_check.py            # report against the baseline
python3 scripts/profiles/drift_check.py --update   # accept the current state
python3 scripts/profiles/drift_check.py --json     # machine-readable
python3 scripts/profiles/drift_check.py --uncontrolled-as-notice  # health mode
```

It compares the newest attributable catalog observation in `codex-tui` rollouts
(or, with `--surface`, `Codex Desktop` rollouts) against a recorded baseline (default
`~/.agents/.dojo-profile-baseline-v2.json`, deliberately outside this public
repository, and **keyed by working directory**) and reports build changes, model changes, a moved or newly
underivable ceiling, saturation starting or stopping, changes to the listed and
uncontrolled entry **multisets**, and estimated listing demand moving under unchanged
membership. Observation timestamps come from catalog records, with a legacy
filename fallback only for captures that lack them. Interactive discovery
excludes subagent forks even when their rollouts contain a copied parent header.
Exit `0` clean, `1` cannot evaluate, `2` drift, `3` blind too long,
`4` saturated.

JSON observations and baselines include `catalog_kind` to distinguish full
renders from reconstructed evidence; older baselines default to `full` when
read. New observation timestamps use timezone-aware ISO 8601. CLI flags and
exit codes are unchanged.

Until the first update writes the new default file, the checker reads the prior
default `~/.agents/.dojo-profile-baseline.json`. The prior file stays available
to earlier checkers after a checkout rollback. If you pass `--baseline`, use
separate files for older and newer checkers so the older one can read its file
after a rollback.

By default only `codex-tui` sessions are read. A machine whose Codex use is the
desktop app has none, so it would be reported blind; pass `--surface "Codex
Desktop"` (repeatable, `--surface codex-tui --surface "Codex Desktop"` accepts
either) to read those. The two interactive surfaces compare as one class: on one
build (0.160.0) their same-day sessions rendered the same entry identities at the
same per-entry cost, and the few-token total gap was the root table, which
varies by working directory and is already keyed by it. That equivalence was
measured on one build, which is why it is opt-in and why a build change is worth
re-checking. `codex exec` cannot be selected: it does not load account-synced
connectors, so it would report phantom removals.

The default remains strict. `--uncontrolled-as-notice` exits `0` with
`state: notice` only when the same-build, non-saturated transition is entirely
vendor/account membership churn and the controlled catalog, surface, ceiling,
and saturation state are unchanged. Exact findings remain in the report;
build, controlled membership, ceiling, and saturation changes remain failures.
This mode is intended for machine-health wrappers, where packaging churn is
observable without declaring the workstation unhealthy.

It **fails closed**: no rollout, an unparseable one, a missing baseline, or
degraded origin classification all report *cannot evaluate*, never clean. A newer
unreadable in-scope observation blocks fallback to an older healthy catalog and
leaves the baseline unchanged, including with `--update`; failures with unknown
time are treated conservatively. Older parse failures remain visible to history
callers without hiding a newer valid observation. A monitor that reports "no drift" when it observed nothing is worse than no
monitor. `--max-blind-days N` extends that to the wrapper's problem: a machine
between interactive sessions has nothing to compare and stays quiet, while one
that has *never* been observed, or not in N days, exits `3`. When evidence
cannot be evaluated, the clock uses the latest valid baseline timestamp
across working directories. With `--cwd`, it uses only that directory's
baseline. Without a threshold, a scheduled check can report healthy forever on
a machine nobody uses interactively.

**Saturation (`4`) is a state, not a change.** Exit `2` answers "did it move?";
a listing that was already clipping when the baseline was recorded has not
moved, so on 2026-08-13 the mini reported `state: clean` while cutting 24 of 48
descriptions mid-word. Exit `4` answers "is it broken?", is derived from the
current observation alone, and repeats on every run until the catalog fits or
the build's ceiling rises — `--update` cannot accept it into a baseline the way
it accepts drift. Precedence, when more than one holds:

| | outranks | because |
|---|---|---|
| `3` blind | `4` saturated | saturation is a present-tense claim, and a stale sample is not evidence of the present |
| `4` saturated | `2` drift | `--update` accepts drift, so reporting clipping as drift announces it once and then debounces it into silence |
| `2` drift | a stale `3` | "A differs from B" stays true however old A and B are |

The report always carries every finding; precedence only decides which word the
exit code says.

It runs in two places, because neither alone is enough:

- **SessionStart hook** (`hooks/session-start-harness-drift.sh`) on whichever
  machine you are working on. The data it reads is written by interactive
  sessions, so the daily driver is the only place it reliably sees anything. It
  is silent on clean and on cannot-evaluate, and speaks on drift, persistent
  blindness, or saturation. `--update` gives it debounce for free: a change is
  reported once and then accepted, so a Codex upgrade does not nag every session.
  Saturation is deliberately exempt from that debounce — the clipped listing it
  describes is the one the session is about to run with.
- **Scheduled** from a deployment's recurring machine-health wrapper, which can
  tell "quiet this week" from "never" and so carries `--max-blind-days`. Such a
  wrapper can also opt into `--uncontrolled-as-notice`; the interactive hook
  stays strict.

Baselines are stored per working directory because a listing is not a property of
the machine alone: Codex loads a project's own `.agents/skills` on top of the
global root. Measured at build 0.144.1, `~/Dev` listed 55 entries while
`~/Dev/dojo` listed 112. A single shared baseline would accept whichever project
was seen last and report ~57 entries added on the next switch, then the reverse
coming back — the check would fire on project switching rather than on drift.
This is the rule already applied to builds, extended to the other axis a sample
belongs to: never compare observations that were never comparable. A baseline
file written before this keying is dropped and re-seeded rather than guessed at,
which costs one silent cycle.

It **fails closed**: no rollout, an unparseable one, a missing baseline, or
degraded origin classification all report *cannot evaluate*, never clean. A newer
unreadable in-scope observation blocks fallback to an older healthy catalog and
leaves the baseline unchanged, including with `--update`; failures with unknown
time are treated conservatively. Older parse failures remain visible to history
callers without hiding a newer valid observation. A monitor that reports "no drift" when it observed nothing is worse than no
monitor. The one exception runs the same way: whether the current listing clips
is knowable from that listing alone, so a missing baseline reports saturation
(`4`) rather than *cannot evaluate* when it does. Falling back to `1` there
would be the same silence by another door, because the scheduled wrapper treats
it as a pass.

A recurring health wrapper should run it with `--update`, so a change is
reported once and then accepted as the new normal; without that, one Codex
upgrade would re-report the same drift every cycle until someone silenced the
job. Notice mode changes only the severity of uncontrolled packaging churn, not
the saved evidence. Saturation is deliberately outside that debounce —
`--update` settles what to compare against next time, and says nothing about
whether the sample was healthy.

## Hook Configuration

Hooks are configured in `.claude/settings.json`. No manual installation is needed: they activate when the repo is opened in Claude Code. No other harness reads that file, so the hooks do not run under Codex.

The SessionStart drift notice (`session-start-skill-drift.sh`) keeps per-checkout
debounce state in `.skill-standardizer/drift-state.json` (gitignored). To force
the next session to re-report current drift, delete that file.

## CI

GitHub Actions runs the repository gate, `scripts/check`, in
`.github/workflows/skill-contract-pilot.yml`. Run the same command before
pushing:

```bash
scripts/check          # every deterministic CI check; exit 1 names each failure
scripts/check --fast   # skips pytest (~0.5 s)
```

The gate covers the strict contract, skill version bumps against `CHECK_BASE`
(default `origin/main`; CI sets the PR base), the four generated-artifact
`--check`s, distribution profiles, links, the AI-slop scan, the comment ratchet
(`scripts/check_comments.py` against `.comment-baseline.json`), and the pytest
regression suite.
It only checks. The workflow keeps commit-subject release classification and
the strict-set report upload as separate steps.

The strict validator gates metadata validity, matching directory/name identity,
and an explicit `workflow` or `reference` type. Recognizable headings, trigger
wording, resource navigation, and length are opt-in (`--authoring-hints`) advisory
hints, never gates. A
`reference` does not receive missing execution/output hints. Warnings exit zero;
passing packaging checks does not demonstrate useful task outcomes.

Hooks enforce packaging and repository consistency at edit-time and session-stop:

- Pre-tool-use hook blocks pushes to protected branches unless the command includes `DOJO_ALLOW_PROTECTED_PUSH=1`. It strips quotes before reading refs, so it catches quoted refs, `src:dst` and `+` refspecs, `refs/heads/` names and `--repo`. It also blocks a read-only command that quotes push text, such as `rg 'git push origin main'`; use the override for those. It guards against honest mistakes, not a determined bypass.
- Pre-tool-use hook validates SKILL.md on every write.
- Stop hooks verify git state, skill structure, and required skill version bumps; uncommitted changes and untracked files block, but unpushed commits never do (push timing is the operator's call).

See `docs/system/skill-contract-v1.md` for the contract checklist and `docs/system/SKILL-BEST-PRACTICES.md` for authoring guidance.

## Optional Skill Dependencies

| Skill | Extra Packages | Env Vars |
|-------|---------------|----------|
| `atlas-imagen` | None (Python standard library only) | `ATLASCLOUD_API_KEY` |
| `gemini-imagen` | `google-genai>=1.0.0`, `Pillow>=10.0.0` | `GEMINI_API_KEY` |
| `gpt-imagen` | `openai>=1.0.0`, `Pillow>=10.0.0` | `OPENAI_API_KEY` |
| `design-md` | `npx` on PATH; pulls `@google/design.md@0.4.0` on first invocation via `scripts/run_cli.sh` | — |
