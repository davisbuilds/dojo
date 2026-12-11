from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "skills" / "write-plan" / "scripts" / "validate_plan.py"
PLAN_BODY = """# One export per request

The accepted ticket defines one publication per request key. The present lookup
happens after publication, so retry can duplicate the side effect. Move the key
lookup before publication and commit the key alongside the published result.

Observe the destination and both responses after interrupting a client. The
retry must reuse the identifier and the destination must contain one export.
Also submit a different key and observe a second export. Keep the operation
read-only during verification of the destination's export count.
"""
SPEC_PATH = "docs/specs/exports-spec.md"


def write_plan(
    root: Path,
    body: str = PLAN_BODY,
    *,
    readiness: str = "ready",
    risk: str = "high",
    spec: str | None = None,
) -> Path:
    path = root / "docs" / "plans" / "exports-plan.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    metadata = (
        "---\ndate: 2026-07-27\nauthor: test-agent\ntopic: exports\nstage: plan\n"
        f"status: draft\nrisk_profile: {risk}\nreadiness: {readiness}\n"
    )
    if spec is not None:
        metadata += f"spec: {spec}\n"
    path.write_text(metadata + "---\n\n" + body, encoding="utf-8")
    return path


def write_spec(
    root: Path, readiness: str = "ready", risk: str = "high", body: str = "- SC-01: One export."
) -> Path:
    path = root / SPEC_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\ndate: 2026-07-27\nauthor: test-agent\ntopic: exports\nstage: spec\n"
        f"status: draft\nrisk_profile: {risk}\nreadiness: {readiness}\n---\n\n{body}",
        encoding="utf-8",
    )
    return path


def run_plan(
    path: Path, *args: str, cwd: Path | None = None
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), str(path), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


@pytest.mark.parametrize("risk", ["routine", "high"])
def test_plan_accepts_compact_prose_with_accepted_ticket_and_no_spec(
    risk: str, tmp_path: Path
) -> None:
    path = write_plan(tmp_path, risk=risk)

    result = run_plan(path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.strip() == f"PASS: {path}"
    assert result.stderr == ""


def test_draft_high_risk_plan_accepts_draft_spec_but_ready_plan_rejects_it(tmp_path: Path) -> None:
    write_spec(tmp_path, readiness="draft")
    path = write_plan(tmp_path, readiness="draft", spec=SPEC_PATH)

    draft = run_plan(path, "--repo-root", str(tmp_path))
    path = write_plan(tmp_path, readiness="ready", spec=SPEC_PATH)
    ready = run_plan(path, "--repo-root", str(tmp_path))

    assert draft.returncode == 0, draft.stdout + draft.stderr
    assert ready.returncode == 1
    assert "linked spec with readiness: ready" in ready.stdout

    write_spec(tmp_path, readiness="ready")
    promoted = run_plan(path, "--repo-root", str(tmp_path))
    assert promoted.returncode == 0, promoted.stdout + promoted.stderr


def test_ready_high_risk_plan_rejects_an_explicit_routine_spec(tmp_path: Path) -> None:
    write_spec(tmp_path, risk="routine")
    result = run_plan(write_plan(tmp_path, spec=SPEC_PATH), "--repo-root", str(tmp_path))

    assert result.returncode == 1
    assert "linked spec with risk_profile: high" in result.stdout


def test_missing_explicit_link_is_checked_on_routine_draft(tmp_path: Path) -> None:
    path = write_plan(tmp_path, risk="routine", readiness="draft", spec=SPEC_PATH)

    result = run_plan(path, "--repo-root", str(tmp_path))

    assert result.returncode == 1
    assert f"linked spec does not exist: {SPEC_PATH}" in result.stdout


def test_linked_spec_target_must_be_a_readable_markdown_artifact(tmp_path: Path) -> None:
    spec_path = write_spec(tmp_path)
    spec_path.write_text("Unrelated notes without frontmatter.", encoding="utf-8")
    path = write_plan(tmp_path, spec=SPEC_PATH)

    result = run_plan(path, "--repo-root", str(tmp_path))

    assert result.returncode == 1
    assert "linked spec has invalid frontmatter" in result.stdout


def test_explicit_link_reports_duplicate_declarations_in_linked_spec(tmp_path: Path) -> None:
    write_spec(tmp_path, body="- SC-01: One export.\n- SC-01: Logs use the same key.")
    path = write_plan(tmp_path, spec=SPEC_PATH)

    result = run_plan(path, "--repo-root", str(tmp_path))

    assert result.returncode == 1
    assert "linked spec has duplicate contract ID SC-01" in result.stdout


@pytest.mark.parametrize("escape", ["../outside-spec.md", "absolute", "jump/outside-spec.md"])
def test_explicit_spec_path_cannot_escape_repository(escape: str, tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    outside = tmp_path / "outside-spec.md"
    outside.write_text(write_spec(root).read_text(encoding="utf-8"), encoding="utf-8")
    (root / "jump").symlink_to(tmp_path, target_is_directory=True)
    path = write_plan(root, spec=str(outside) if escape == "absolute" else escape)

    result = run_plan(path, "--repo-root", str(root))

    assert result.returncode == 1
    assert "frontmatter 'spec' must be repository-relative" in result.stdout


def test_task_blocks_and_numbered_dependencies_are_optional_but_checked(tmp_path: Path) -> None:
    tasks = (
        "\n## Task 1: Record the publication key\n\n"
        "Store the key with the result.\n\n"
        "### Task 2: Retry the export\n\n"
        "**Dependencies**: Task 1\n"
    )
    path = write_plan(tmp_path, PLAN_BODY + tasks)

    valid = run_plan(path)
    write_plan(tmp_path, PLAN_BODY + tasks.replace("Task 1\n", "Task 9\n"))
    dangling = run_plan(path)
    write_plan(tmp_path, PLAN_BODY + tasks + "\n### Task 01: Duplicate\n")
    duplicate = run_plan(path)

    assert valid.returncode == 0, valid.stdout + valid.stderr
    assert dangling.returncode == 1
    assert "unknown dependency Task 9" in dangling.stdout
    assert duplicate.returncode == 1
    assert "duplicate task number Task 1" in duplicate.stdout


@pytest.mark.parametrize("closing_heading", ["### Follow-up", "## Follow-up"])
def test_nested_headings_keep_fields_in_their_task(
    closing_heading: str, tmp_path: Path
) -> None:
    target = tmp_path / "export.py"
    target.write_text("exports = []\n", encoding="utf-8")
    body = (
        PLAN_BODY + "\n### Task 1: Reserve the key\n\n"
        "### Task 2: Publish the export\n\n"
        "#### Context\n\n**Dependencies**: Task 1\n\n"
        "#### Existing implementation\n\nThe older ticket discussed Task 99.\n\n"
        "**Files**\n\n- Modify: `export.py`\n\n"
        f"{closing_heading}\n\n**Dependencies**: Task 404 in a separate project.\n"
    )
    path = write_plan(tmp_path, body)

    valid = run_plan(path, "--repo-root", str(tmp_path))
    target.unlink()
    write_plan(tmp_path, body.replace("**Dependencies**: Task 1", "**Dependencies**: Task 9"))
    invalid = run_plan(path, "--repo-root", str(tmp_path))

    assert valid.returncode == 0, valid.stdout + valid.stderr
    assert invalid.returncode == 1, invalid.stdout + invalid.stderr
    assert "Task 2: unknown dependency Task 9" in invalid.stdout
    assert "Task 2: missing modified file: export.py" in invalid.stdout
    assert "Task 99" not in invalid.stdout
    assert "Task 404" not in invalid.stdout


def test_task_like_examples_and_prose_are_not_reference_declarations(tmp_path: Path) -> None:
    path = write_plan(
        tmp_path,
        PLAN_BODY + "\n## Task 1: Record the publication key\n"
        "Ticket history mentions Task 9.\n\n"
        "```markdown\n## Task 1: Sample only\n**Dependencies**: Task 10\n```\n",
    )

    result = run_plan(path)

    assert result.returncode == 0, result.stdout + result.stderr


def test_modified_files_resolve_and_future_create_paths_are_allowed(tmp_path: Path) -> None:
    target = tmp_path / "publish.py"
    target.write_text("def publish(): pass\n", encoding="utf-8")
    (tmp_path / "export.py").write_text("exports = []\n", encoding="utf-8")
    body = (
        PLAN_BODY + "\n### Task 1: Persist the key\n\n**Files**\n\n"
        "- Modify: `export.py`, `publish.py` (update `publish`)\n"
        "- Create: `ledger.py`\n- Test: `tests/test_export.py`\n"
    )
    path = write_plan(tmp_path, body, readiness="draft", risk="routine")

    valid = run_plan(path, "--repo-root", str(tmp_path))
    target.unlink()
    missing = run_plan(path, "--repo-root", str(tmp_path))

    assert valid.returncode == 0, valid.stdout + valid.stderr
    assert missing.returncode == 1
    assert "missing modified file: publish.py" in missing.stdout


def test_modified_file_path_cannot_escape_repository(tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    (tmp_path / "export.py").write_text("exports = []\n", encoding="utf-8")
    (root / "export.py").symlink_to(tmp_path / "export.py")
    path = write_plan(
        root, PLAN_BODY + "\n### Task 1: Persist the key\n\n**Files**\n\n- Modify: `export.py`\n"
    )

    result = run_plan(path, "--repo-root", str(root))

    assert result.returncode == 1
    assert "invalid repository path: export.py" in result.stdout


def test_traceability_checks_explicit_references_without_requiring_id_coverage(tmp_path: Path) -> None:
    unknown_id = "SC-99"
    write_spec(
        tmp_path,
        body="- SC-01: One export.\n- SC-02: Distinct keys differ.\n"
        f"The old checklist mentioned {unknown_id} as an example.",
    )
    body = (
        PLAN_BODY + "\n### Task 1: Persist the key\n\n## Traceability\n\n"
        "| Expectation | Work | Observation |\n| --- | --- | --- |\n"
        "| SC-01 | Task 1 | Observe the export. |\n"
    )
    path = write_plan(tmp_path, body, spec=SPEC_PATH)

    valid = run_plan(path, "--repo-root", str(tmp_path))
    write_plan(tmp_path, body.replace("| SC-01 | Task 1 |", f"| {unknown_id} | Task 9 |"), spec=SPEC_PATH)
    invalid = run_plan(path, "--repo-root", str(tmp_path))

    assert valid.returncode == 0, valid.stdout + valid.stderr
    assert invalid.returncode == 1
    assert f"unknown linked spec ID {unknown_id}" in invalid.stdout
    assert "traceability references unknown Task 9" in invalid.stdout


def test_external_repository_root_discovers_from_plan_path(tmp_path: Path) -> None:
    repo = tmp_path / "consumer"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    write_spec(repo)
    path = write_plan(repo, spec=SPEC_PATH)

    result = run_plan(path, "--strict-filename", cwd=REPO_ROOT)

    assert result.returncode == 0, result.stdout + result.stderr


def test_missing_git_root_uses_cwd_and_can_be_overridden(tmp_path: Path) -> None:
    repo = tmp_path / "project"
    write_spec(repo)
    path = write_plan(tmp_path / "handoff", spec=SPEC_PATH)

    from_project = run_plan(path, cwd=repo)
    relocated = run_plan(path, "--repo-root", str(repo), cwd=tmp_path)

    assert from_project.returncode == 0, from_project.stdout + from_project.stderr
    assert relocated.returncode == 0, relocated.stdout + relocated.stderr


def test_discover_repo_root_survives_deleted_cwd(tmp_path: Path) -> None:
    spec = importlib.util.spec_from_file_location("validate_plan", SCRIPT_PATH)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    plan = write_plan(tmp_path)
    deleted = tmp_path / "gone"
    deleted.mkdir()
    original = Path.cwd()
    os.chdir(deleted)
    deleted.rmdir()
    try:
        root = module.discover_repo_root(plan)
    finally:
        os.chdir(original)

    assert root == plan.parent.resolve()


def test_missing_plan_still_reports_validation_error_without_traceback(tmp_path: Path) -> None:
    path = tmp_path / "missing-plan.md"

    result = run_plan(path, "--strict-filename")

    assert result.returncode == 1
    assert f"File not found: {path}" in result.stdout
    assert result.stderr == ""


def test_non_markdown_binary_target_reports_validation_error_without_traceback(tmp_path: Path) -> None:
    path = tmp_path / "not-a-plan.bin"
    path.write_bytes(b"\xff\xfe")

    result = run_plan(path)

    assert result.returncode == 1
    assert f"Not a markdown file: {path}" in result.stdout
    assert result.stderr == ""
