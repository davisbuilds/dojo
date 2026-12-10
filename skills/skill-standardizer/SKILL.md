---
name: skill-standardizer
description: Use when skill copies drift across repositories or agent globals and you need canonicalization, drift auditing, and safe synchronization across local and global skills directories.
skill-type: workflow
version: 2.2.1
---

# Skill Standardizer

Standardizes and unifies skills across canonical, global, and local mirrors.

## What This Skill Solves

Use this skill when you see recurring problems like:
- multiple copies of the same skill with content drift
- platform-specific logic mixed into core `SKILL.md` behavior
- local project installs duplicating global installs
- uncertainty about which copy is canonical

This skill provides a deterministic workflow:
1. Discover roots and classify scope.
2. Audit byte-level and semantic drift.
3. Generate actions (dry run by default), including deprecated-name replacement when configured by policy.
4. Apply synchronization with verified replacements and recoverable rollback.
5. Re-audit and report final state.

## Canonical Model

Default policy:
- Repository `skills/` is canonical when discoverable.
- User global roots are mirrors:
  - `~/.agents/skills` (override: `AGENTS_HOME`)
  - `~/.codex/skills` (override: `CODEX_HOME`)
  - `~/.claude/skills` (override: `CLAUDE_HOME`)
  - `~/.gemini/config/skills` (override: `GEMINI_HOME`)
- Plugin caches (for example `~/.claude/plugins/cache`) are excluded by default.

If no canonical repo is discoverable from current working directory, operate in global/local audit mode and avoid canonical overwrite actions.

## Local vs Global Policy

Default local policy is `prefer-global-link`:
- If a skill exists both locally and globally, local copy should be replaced with a symlink to the preferred global copy.
- If local differs, back it up before relinking.
- Allow explicit keep-local exceptions when needed.

Default global policy is `prefer-primary-link`:
- Keep a concrete copy in the primary global root (`~/.agents/skills` by default).
- Keep secondary globals (`~/.codex/skills`, `~/.claude/skills`, `~/.gemini/config/skills`) as symlinks to that primary copy.
- This avoids duplicate skill entries in clients that aggregate multiple global roots.
- Use `--global-policy mirror-copy` when fully independent per-global copies are required.

Codex/Agents dedupe guard (enabled by default):
- `--codex-agents-dedupe` keeps `~/.agents/skills` authoritative for Codex-facing catalogs.
- When enabled, `~/.codex/skills/<skill>` is relinked to `~/.agents/skills/<skill>` to avoid duplicate entries in Codex dropdowns.
- Use `--no-codex-agents-dedupe` only if you explicitly need separate Codex copies.

Preferred global precedence:
1. `~/.agents/skills`
2. `~/.codex/skills`
3. `~/.claude/skills`
4. `~/.gemini/config/skills`

`skill-installer` has [Claude-only global placement](references/policy.md#claude-only-skill-installer)
because Codex bundles its own installer. Audit and sync keep the Claude install
concrete regardless of the selected global policy.

## Rename Policy

Deprecated skill names can be mapped to canonical replacements.

Current built-in mapping:
- `error-handling-review` -> `local-review`
- `type-design-review` -> `local-review`
- `agent-native-architecture` -> `agent-native-design`
- `json-canvas` -> `obsidian`
- `obsidian-markdown` -> `obsidian`
- `obsidian-bases` -> `obsidian`
- `obsidian-canvas` -> `obsidian`
- `imagegen` -> `gpt-imagen`
- `create-cli` -> `cli-design`

When a deprecated skill name is found:
- audit should report it explicitly instead of treating it as an unrelated extra directory
- sync should back up the deprecated copy, install the canonical replacement in the same root, and remove the old name
- secondary globals and local duplicates should still follow the normal link/copy policy for the replacement skill

Re-audit after applying a rename. If the primary replacement was absent at
planning time, the first sync can install concrete secondary copies. Apply the
remaining relink actions and audit again to confirm the final topology.

## Scripts

Run from anywhere; scripts auto-discover repo root when possible.

- `scripts/discover.py`
  - Resolves canonical root, target roots, and discovered skills.
- `scripts/audit.py`
  - Detects drift and emits a JSON report plus readable summary.
  - Reports each copy's version against its source as `behind`, `ahead`, `equal`,
    `divergent`, or `unknown`. These deltas are informational: they never plan
    actions or change the exit code. See [version deltas](references/policy.md#version-deltas).
  - Use `--skill <name>` to limit planning to one skill; repeat for multiple skills.
  - Exit codes: `0` no drift, `2` drift found (one or more actions planned), `1` error.
  - Warning-level issues that plan no action (for example an unrecognized non-skill directory) are reported but do not change the exit code.
  - Use `--ignore-dir <name>` to treat a directory as a non-skill support dir; repeat for multiple names.
- `scripts/sync.py`
  - Applies planned actions (copy/symlink), verifies replacements, and preserves unique prior contents.
  - Use `--skill <name>` to apply only the selected skill's planned changes.
  - Use `--ignore-dir <name>` as with `audit.py`.
  - Default is dry run; use `--apply` to execute.

## Non-Skill Directories

A directory inside a skills root that has no `SKILL.md` is normally reported as
`INVALID_SKILL_DIR` — or as `DANGLING_SKILL_LINK` when the entry is a symlink
whose target no longer exists, since that is repaired by recreating the link
rather than by authoring a file. Three kinds are exempt:

- **Underscore-prefixed** (`skills/_fragments`) — the convention for support
  directories this repo owns. Preferred for anything you control.
- **Known tool-owned dirs** — `KNOWN_NON_SKILL_DIRS` in
  `scripts/skill_standardizer_lib.py`, keyed by root kind so an exemption cannot
  leak into a root it was not meant for. `codex-primary-runtime` in
  `~/.codex/skills` and `synced` in `~/.claude/skills` (Claude Code's cache of
  account-synced skills) are exempt this way: their tools own those paths, so
  they cannot be renamed to the underscore convention.
- **`--ignore-dir <name>`** — ad-hoc, for a directory you cannot rename and that
  is not worth a built-in entry.

Add a built-in entry when a directory is permanent and tool-owned; use the flag
otherwise. Sync never writes to an exempt name: a canonical skill with the same
name is reported as `RESERVED_NAME_COLLISION` in that root and left untouched.

## Standard Workflow

### 1) Discover

```bash
python3 <skill-dir>/scripts/discover.py
```

### 2) Audit (dry run)

```bash
python3 <skill-dir>/scripts/audit.py \
  --global-policy prefer-primary-link \
  --format text
```

Optional JSON report:

```bash
python3 <skill-dir>/scripts/audit.py \
  --format json \
  --report-out /tmp/skill-drift-report.json
```

### 3) Apply Synchronization

```bash
python3 <skill-dir>/scripts/sync.py \
  --global-policy prefer-primary-link \
  --apply
```

### 4) Verify

```bash
python3 <skill-dir>/scripts/audit.py \
  --global-policy prefer-primary-link \
  --format text
```

## Fix Duplicate Global Skill Entries

When a skill appears multiple times in a client catalog, normalize globals to primary+links:

```bash
python3 <skill-dir>/scripts/sync.py \
  --global-policy prefer-primary-link \
  --enforce-mirror \
  --apply
```

For targeted fixes, scope the operation to the affected skill:

```bash
python3 <skill-dir>/scripts/sync.py \
  --skill api-design \
  --global-policy prefer-primary-link \
  --enforce-mirror \
  --apply
```

`--skill` is repeatable. In selected-skill mode, audits and sync plans hide unrelated invalid directories and unrelated canonical skills. Deprecated aliases remain in scope when the replacement or any alias that resolves to it is selected. `--enforce-mirror` only mirrors into secondary global roots that already exist on disk; absent harness directories are skipped rather than created.

## Intersection Mode

Use `--only-existing` to restrict canonical sync to skills already installed in target roots. This prevents adding new skills that happen to exist in the canonical repo but were never installed globally.

```bash
python3 <skill-dir>/scripts/sync.py \
  --only-existing \
  --global-policy prefer-primary-link \
  --apply
```

## Topology Normalization

Use `--normalize-primary` to promote concrete skills from secondary globals (`~/.codex/skills`, `~/.claude/skills`, `~/.gemini/config/skills`) to the primary global root (`~/.agents/skills`) and replace the secondary copies with symlinks. This is useful when skills were originally installed in a secondary root and need to be consolidated.

```bash
python3 <skill-dir>/scripts/sync.py \
  --normalize-primary \
  --global-policy prefer-primary-link \
  --apply
```

## Recovery Policy

Use Git for committed skill versions. During apply, move old entries aside until
replacement verification succeeds. Then discard only copies that exactly match
a committed skill tree, or symlinks whose target text is recorded. Preserve
untracked files, local edits, and uncertain contents; never age them out by count.
If apply or recording fails, keep available rollback data. Recovery is manual.

`--backup-root` defaults to `.skill-standardizer/backups` relative to the working
directory. Its `records/` directory holds small recovery records with Git
coordinates, destination paths, and fingerprints instead of duplicate content.
See [policy details](references/policy.md#recovery-and-retention) for proof limits.

To inspect older standardizer backups, run:

```bash
python3 <skill-dir>/scripts/cleanup_backups.py \
  --backup-root <backup-directory> --canonical-root <repo>/skills
```

Add `--apply` to remove proven recoverable entries after reviewing the result.
Unmatched entries remain. The former `--keep-backups` option is removed.

## Safety Rules

- Never mutate plugin cache directories unless explicitly included.
- Stage prior contents before replacement; discard only after verification and a saved recovery record.
- Never remove a deprecated skill name without creating or confirming the canonical replacement in that root.
- Always print resolved canonical and target roots before applying.
- If no canonical root is found, restrict apply actions to explicit local/global normalization.

## Notes On Portability

Keep core policy and decision logic model-agnostic in `SKILL.md` and scripts.
Platform-specific command syntax or orchestration belongs in optional wrappers or references.

See `references/policy.md` for policy details and tradeoffs.

## When To Use

- When skill copies drift across repository, global, and local directories
- When duplicate skill entries appear in agent client catalogs
- When uncertainty exists about which copy of a skill is canonical
- After adding or updating skills that exist in multiple roots

## Output

- A drift audit report (text or JSON) listing all discovered skills, their sync status, and version deltas
- Recovery records for applied changes, plus preserved copies of unique or uncertain prior contents
- Symlinks replacing duplicate copies to point at the canonical or primary source

## Verification

- Post-sync audit exits with code `0` (no drift remaining). Remaining warning-level
  issues about non-skill directories are informational and do not fail this check.
- All symlinks resolve to valid targets
- No plugin cache directories were mutated unless explicitly included
- Canonical and target roots are printed before any apply operation

## Sibling skills

Part of the skill-management toolchain (maintenance).

- `skill-installer` — common upstream. Use this skill after installing across multiple agent homes to consolidate copies.
- `skill-evals` — run after sync to confirm copies still pass the contract.
- `find-skills` — discovery. Orthogonal to drift management.
