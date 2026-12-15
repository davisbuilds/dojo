# skill-evals Contracts

## `validate_skill_contract.py`

### CLI

```bash
python3 skills/skill-evals/scripts/validate_skill_contract.py \
  --skills-root skills \
  --strict --json
```

Metadata validation gates release; heading, trigger wording, resource navigation,
and length checks require `--authoring-hints` and are advisory even in strict mode. Strict mode additionally
requires a matching directory/name and a declared skill type. Warnings exit zero;
required failures exit one. Reports are optional via `--markdown <path>` and
record whether authoring hints ran, including when both modes produce a clean result.
`line_count` counts actual lines including frontmatter, not tokens. See the
repository contract for exact checks. No result here proves behavioral quality.

### Output shape (JSON mode)

```json
{
  "summary": {
    "total": 0,
    "pass": 0,
    "warn": 0,
    "fail": 0,
    "strict": false,
    "authoring_hints": false
  },
  "skills": [
    {
      "skill": "deep-research",
      "path": "skills/deep-research/SKILL.md",
      "status": "pass|warn|fail",
      "line_count": 0,
      "checks": {
        "frontmatter_valid": { "status": "pass|fail", "required": true, "message": "..." }
      }
    }
  ]
}
```

## `run_trigger_evals.py`

### Input shape

```json
{
  "cases": [
    {
      "id": "dr-implicit-1",
      "type": "implicit|explicit|contextual|negative",
      "prompt": "Need source-backed latest analysis with citations",
      "known_hard": false,
      "expected": {
        "trigger": ["deep-research"],
        "avoid": ["gpt-imagen"]
      }
    }
  ]
}
```

`trigger` may list more than one acceptable skill (routing to any of them
passes). An empty `trigger` marks a "matches nothing" case: every `avoid` skill
must stay under the match-nothing floor. `known_hard` (optional, default
`false`) flags a genuine lexical-ceiling collision; its assertions are tallied
separately and excluded from `failed`.

### Assertion models

- **ranking** (default): the top-scoring skill must be an expected `trigger`;
  each `avoid` must score strictly below the winner.
- **threshold** (`--threshold`): each labeled skill is compared to an absolute
  per-type threshold — the older model, retained for fixtures that want it.

### Output shape (JSON mode)

```json
{
  "summary": {
    "cases": 0,
    "assertions": 0,
    "passed": 0,
    "failed": 0,
    "known_hard_passed": 0,
    "known_hard_failed": 0,
    "mode": "ranking"
  },
  "skills": [
    {
      "skill": "deep-research",
      "tp": 0,
      "fp": 0,
      "tn": 0,
      "fn": 0,
      "precision": 0,
      "recall": 0,
      "f1": 0
    }
  ],
  "assertions": [
    {
      "case_id": "dr-implicit-1",
      "skill": "deep-research",
      "expected": true,
      "predicted": true,
      "score": 0.0,
      "passed": true,
      "type": "implicit",
      "winner": "deep-research"
    }
  ]
}
```

## `check_skill_versions.py`

### CLI

```bash
python3 skills/skill-evals/scripts/check_skill_versions.py --base origin/main
```

### Behavior

- Collects release-relevant changes under `skills/<name>/`.
- Compares against the merge base of `--base` and `HEAD`: committed changes since that fork point, plus staged, unstaged, and (unless `--no-untracked`) untracked files. A checkout that is only behind its base has no changes to compare. Without a merge base, such as in a shallow clone, the check fails and says so.
- Compares each changed skill's version with its version at the merge base.
- Ignores generated Codex sidecars, changelog-only edits, bytecode, and cache files.
- Allows the first migration from an unversioned base skill.
- Requires later changed skills to increase their SemVer release and include a `CHANGELOG.md` entry with a `## <version> - YYYY-MM-DD` heading and at least one nonempty bullet.
