"""The push guard must block every spelling of a push to a protected branch."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / "hooks" / "pre-tool-use-git-push-protected-branch.sh"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    return tmp_path


def run(repo: Path, command: str, branch: str = "feature") -> int:
    subprocess.run(["git", "symbolic-ref", "HEAD", f"refs/heads/{branch}"], cwd=repo, check=True)
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})
    return subprocess.run(
        ["bash", str(HOOK)], cwd=repo, input=payload, capture_output=True, text=True
    ).returncode


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main",
        "git push origin feature:main",
        "git push origin HEAD:main",
        "git push origin HEAD:refs/heads/main",
        "git push origin +main",
        "git push origin +feature:main",
        "git push --force origin main",
        "git push --all origin",
        "git -C . push origin main",
        "git status && git push origin main",
        'git push origin "main"',
        "git push origin 'main'",
        "git push origin \\main",
        "git push origin 'HEAD:main'",
        'git push origin "HEAD:main"',
        'git push origin HEAD:"main"',
        "git push origin 'feature:refs/heads/main'",
        "git push origin refs/heads/feature:refs/heads/main",
        'git push origin "+main"',
        "git push origin '+HEAD:main'",
        "git push origin :main",
        "git push origin --delete main",
        "git push --repo origin main",
        "git push --repo=origin main",
        "git push --repo origin HEAD:main",
        "git push origin \\\nmain",
        "git push origin $(git branch --show-current):main",
        "git push origin `git branch --show-current`:main",
        '"git" push origin main',
        'bash -c "git push origin main"',
        "echo $(git push origin main)",
        'git -c "user.name=A B" push origin main',
        "bash -lc 'git push origin main'",
        'sh -c "git push origin \\"main\\""',
        'eval "git push origin main"',
        "git push origin -- main",
        'echo "$(printf \')\'; git push origin main)"',
        'echo "$(echo \\); git push origin main)"',
        "sudo bash -c 'git push origin main'",
        "env FOO=1 bash -c 'git push origin main'",
        'FOO=1 eval "git push origin main"',
        "cat <<'EOF'\ndon't\nEOF\ngit push origin main",
        "cat <<EOF\ndon't\nEOF\ngit push origin main; echo 'x'",
        "cat <<-EOF\n\tdon't\n\tEOF\ngit push origin main",
        "cat <<EOF\n$(git push origin main)\nEOF",
        'echo "$( # )\ngit push origin main\n)"',
        "echo 'unterminated; git push origin main",
        "git push origin $'main'",
        "echo $'it\\'s'; git push origin main; echo $'don\\'t'",
    ],
)
def test_pushes_to_main_are_blocked_from_any_branch(repo: Path, command: str) -> None:
    assert run(repo, command) == 2


@pytest.mark.parametrize(
    "command",
    [
        "git push",
        "git push origin",
        "git push origin HEAD",
        "git push origin +HEAD",
        "git push origin @",
        "git push --repo=origin",
        'git push -u origin "$(git branch --show-current)"',
        "git push origin $(git rev-parse --abbrev-ref HEAD)",
        "git push origin `git symbolic-ref --short HEAD`",
    ],
)
def test_pushes_of_the_current_branch_are_blocked_on_main(repo: Path, command: str) -> None:
    assert run(repo, command, branch="main") == 2
    assert run(repo, command, branch="feature") == 0


@pytest.mark.parametrize(
    "command",
    [
        "git push origin feature",
        "git push origin +feature",
        "git push origin main:feature",
        "git push -u origin feature",
        'git commit -m "do not push origin main"',
        "git log main..feature",
        "echo git push origin main-backup",
        "DOJO_ALLOW_PROTECTED_PUSH=1 git push origin main",
        "git push origin maintenance",
        "git push origin feat/main-menu",
        'git push origin "feat/main-menu"',
        "git push origin 'HEAD:maintenance'",
        "git push origin feature:refs/heads/main-backup",
        "git push origin +main-old",
        "git push origin main:feat/main-menu",
        "git push --repo=origin feature",
        "git push --repo origin maintenance",
        "git push -o ci.skip origin feature",
        'git push -u origin "$(git branch --show-current)"',
        "git push origin `git branch --show-current`",
        "rg 'git push origin main' docs",
        "printf '%s\\n' 'git push origin main'",
        'echo "git push origin main"',
        'git commit -m "git push origin main; git push origin HEAD:main"',
        "rg '$(git push origin main)' docs",
        "git push origin feature # not main",
        "printf '%s\\n' bash -c 'git push origin main'",
        "echo eval 'git push origin main'",
        "cat <<'EOF'\n$(git push origin main)\nEOF",
        "git commit -F - <<'EOF'\nfix: don't push\n\ngit push origin main\nEOF",
        "cat <<< 'git push origin main'",
        "echo $'it\\'s git push origin main'",
    ],
)
def test_other_commands_are_allowed(repo: Path, command: str) -> None:
    assert run(repo, command) == 0


@pytest.mark.parametrize(
    "command",
    [
        'git push origin "$BRANCH"',
        "git push origin HEAD:${target}",
        "git push origin $(echo main)",
        "git push origin `echo main`",
    ],
)
def test_destinations_that_depend_on_expansion_are_blocked(repo: Path, command: str) -> None:
    assert run(repo, command) == 2
