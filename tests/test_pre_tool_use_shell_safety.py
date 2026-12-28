from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
HOOK = REPO_ROOT / "hooks" / "pre-tool-use-shell-safety.sh"


def run(
    command: str | None,
    tool_name: str = "Bash",
    raw: str | None = None,
    ostype: str | None = None,
):
    payload = raw if raw is not None else json.dumps(
        {"tool_name": tool_name, "tool_input": {"command": command}}
    )
    env = None if ostype is None else {**os.environ, "OSTYPE": ostype}
    proc = subprocess.run(
        ["bash", str(HOOK)], input=payload, capture_output=True, text=True, env=env
    )
    return proc


def warnings_of(proc) -> str:
    """Return the additionalContext text, or '' when the hook stayed silent."""
    if not proc.stdout.strip():
        return ""
    return json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]


@pytest.mark.parametrize(
    "command",
    [
        "for f in $FILES; do echo $f; done",
        "rg -rn pattern",
        "path=/tmp/x",
        "git grep -nE 'import\\s+json'",
        "echo hello",
    ],
)
def test_always_exits_zero(command: str) -> None:
    """Warn-only by contract: a false positive must never stop work."""
    assert run(command).returncode == 0


def test_warns_on_unquoted_variable_for_loop() -> None:
    w = warnings_of(run("for s in $RETIRE; do check $s; done"))
    assert "word-split" in w


def test_warns_on_braced_form() -> None:
    assert "word-split" in warnings_of(run("for x in ${LIST}; do echo $x; done"))


@pytest.mark.parametrize(
    "command",
    [
        'for x in "${arr[@]}"; do echo "$x"; done',
        "for f in *.md; do echo $f; done",
        "for f in $(ls); do echo $f; done",
        "for i in 1 2 3; do echo $i; done",
    ],
)
def test_does_not_warn_on_correct_loops(command: str) -> None:
    assert warnings_of(run(command)) == ""


@pytest.mark.parametrize(
    "command",
    [
        "rg -rn foo",
        "rg -r x pattern",
        "rg -rln thing",
        "rg foo -rn",
        "ls | rg -rn foo",
        "cd src && rg -rn foo",
        "rg -n a | rg -r b c",
    ],
)
def test_warns_on_rg_replace_cluster(command: str) -> None:
    assert "--replace" in warnings_of(run(command))


@pytest.mark.parametrize(
    "command",
    [
        "rg -n pattern",
        "rg -l pattern",
        "rg --replace X pattern",
        "rg pattern",
        "grep -rn pattern .",
        "rg -n pattern | sort -rn",
        "git log -r | rg -n pattern",
        "rg -l pattern && ls -r",
        "rg -n pattern; sqlite3 -readonly db 'select 1'",
        "rg -n pattern\ntail -r file",
    ],
)
def test_does_not_warn_on_correct_rg(command: str) -> None:
    assert warnings_of(run(command)) == ""


def test_warns_on_reserved_path_variable() -> None:
    assert "masks command lookup" in warnings_of(run("path=/usr/local/bin; ls"))


def test_does_not_warn_on_ordinary_variable() -> None:
    assert warnings_of(run("mypath=/usr/local/bin; ls")) == ""


@pytest.mark.parametrize(
    "raw",
    ["", "not json at all", "{}", '{"tool_name": "Read"}'],
)
def test_degrades_silently_on_bad_input(raw: str) -> None:
    """This runs ahead of every Bash call; unexpected input must be a no-op."""
    proc = run(None, raw=raw)
    assert proc.returncode == 0
    assert proc.stdout.strip() == ""


def test_ignores_non_bash_tools() -> None:
    proc = run("for x in $V; do :; done", tool_name="Write")
    assert proc.returncode == 0 and proc.stdout.strip() == ""


def test_multiple_traps_reported_together() -> None:
    w = warnings_of(run("for s in $LIST; do rg -rn $s; done"))
    assert "word-split" in w and "--replace" in w


def test_warns_when_multiword_loop_item_is_used_unquoted() -> None:
    """The exact shape that reported four passing CI checks as stale."""
    w = warnings_of(run('for c in "scripts/gen.py --check"; do python3 $c; done'))
    assert "ONE argument" in w


@pytest.mark.parametrize(
    "command",
    [
        'for c in "one.py" "two.py"; do python3 $c; done',
        'for c in "a.py --check"; do python3 "$c"; done',
        'for c in "a.py --check"; do echo done; done',
    ],
)
def test_does_not_warn_on_safe_multiword_forms(command: str) -> None:
    assert warnings_of(run(command)) == ""


@pytest.mark.parametrize(
    "command",
    [
        "grep -rn foo --include=*.ts src",
        "grep -rn foo src --include=*.{ts,tsx}",
        "grep -rln x . --exclude=*.min.js",
        "grep -r --include=*.py -n foo .",
        "grep -rn foo . --exclude-dir=node_*",
        "cd src && grep -rn foo --include=*.ts . | head",
    ],
)
def test_warns_on_unquoted_include_glob(command: str) -> None:
    assert "no matches found" in warnings_of(run(command))


@pytest.mark.parametrize(
    "command",
    [
        "grep -rn foo --include='*.ts' src",
        'grep -rn foo --include="*.ts" src',
        r"grep -rn foo --include=\*.ts src",
        "grep -rn foo --include=main.ts src",
        "rg -n foo -g '*.ts'",
        "echo 'use --include=*.ts here'",
    ],
)
def test_does_not_warn_on_quoted_include_glob(command: str) -> None:
    assert warnings_of(run(command)) == ""


@pytest.mark.parametrize(
    "command",
    [
        "git show $rev:tests/a.py",
        'git show "$sha:scripts/x.sh"',
        "git cat-file -p $R:hooks/pre-commit",
        'for c in a b; do echo "$c: $(git show $c:lib/x.ts | wc -l)"; done',
    ],
)
def test_warns_on_colon_modifier_after_bare_variable(command: str) -> None:
    assert "modifier" in warnings_of(run(command))


@pytest.mark.parametrize(
    "command",
    [
        "git show ${rev}:tests/a.py",
        'git show "$rev":tests/a.py',
        'git show "${sha}:scripts/x.sh"',
        "export PATH=$PATH:/opt/bin",
        'curl "http://$host:8080/health"',
        "echo '$rev:tests'",
        r"echo \$rev:tests",
        'scp a.txt "mac-mini:$dir/"',
    ],
)
def test_does_not_warn_on_safe_colon_forms(command: str) -> None:
    assert warnings_of(run(command)) == ""


def test_does_not_warn_on_rg_flag_text_inside_single_quotes() -> None:
    """A search pattern that mentions the trap is not an rg invocation."""
    assert warnings_of(run("grep -n -iE 'trap|rg -r|word-split' AGENTS.md")) == ""


@pytest.mark.parametrize(
    "command",
    [
        "printf '%s\\n' \"don't\"; rg -rn 'TODO' .",
        "echo \"it's here\" && grep -rn foo --include=*.ts .",
        "cat <<'EOF'\nIt's a note\nEOF\nrg -rn foo",
        "echo 'it'\\''s'; git show $rev:tests/a.py",
    ],
)
def test_apostrophes_do_not_hide_later_commands(command: str) -> None:
    assert warnings_of(run(command)) != ""


@pytest.mark.parametrize(
    "command",
    [
        'echo "Use --include=*.ts when searching"',
        'gh pr comment 1 --body "Quote it: grep -r --include=*.ts"',
    ],
)
def test_does_not_warn_on_include_glob_inside_double_quotes(command: str) -> None:
    assert warnings_of(run(command)) == ""


def test_still_warns_on_include_glob_after_a_double_quoted_pattern() -> None:
    assert "no matches found" in warnings_of(run('grep -rn "a b" --include=*.ts .'))


def test_still_warns_on_colon_modifier_inside_double_quotes() -> None:
    assert "modifier" in warnings_of(run('echo "see $rev:tests/a.py"'))


def test_warns_on_include_glob_in_command_substitution_inside_double_quotes() -> None:
    command = 'echo "count: $(grep -rn --include=*.go foo . | wc -l)"'
    assert "no matches found" in warnings_of(run(command))


def test_single_quotes_inside_command_substitution_are_still_stripped() -> None:
    assert warnings_of(run("echo \"$(grep -c 'rg -rn' notes.md)\"")) == ""


@pytest.mark.parametrize(
    "command",
    [
        r"git grep -nE 'import\s+json' -- '*.py'",
        r'git grep -n -E "DEFAULT_MODEL\s*=" $rev -- src',
        r"git grep -nE 'mypy|pyright|\bty\b' -- pyproject.toml",
        r'git -C $repo grep -n -i -E "fn add\b|fn exposure" "$rev" -- src',
        r"git grep --extended-regexp -n 'key\d+' | head",
        r"cd repo && git grep -c -E '^\w+ =' HEAD",
        r'git grep -nE "import\\s+json"',
    ],
)
def test_warns_on_class_escape_in_git_grep_extended_regex(command: str) -> None:
    assert "git grep -E" in warnings_of(run(command, ostype="darwin24"))


@pytest.mark.parametrize(
    "command",
    [
        "git grep -nE 'import[[:space:]]+json'",
        r"git grep -n 'import\s+json'",
        r"git grep -nP 'import\s+json'",
        r"git grep -nE 'a|b' | sed -E 's/\s+$//'",
        r"""rg -n 'git grep -E "a\sb"' docs""",
        r"git grep -nE 'C:\\src'",
        r'git grep -nE "C:\\\\src"',
        r"grep -nE 'import\s+json' setup.py",
    ],
)
def test_does_not_warn_on_supported_git_grep_patterns(command: str) -> None:
    assert warnings_of(run(command, ostype="darwin24")) == ""


def test_git_grep_class_escape_is_quiet_off_macos() -> None:
    command = r"git grep -nE 'import\s+json'"
    assert warnings_of(run(command, ostype="linux-gnu")) == ""
