from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC_BODY = """# Keep exports consistent across retries

A connection can drop after the export finishes and before the client receives
the response. For the same request key, only one export may be published.

## Acceptance and how to observe it

Interrupt a client after publication, then retry with the same key. Both
responses must name the same export and the destination must contain one copy.
Repeat with a different key and verify that a second export is published.
"""


def run_validator(kind: str, path: Path, *args: str) -> subprocess.CompletedProcess[str]:
    script = REPO_ROOT / "skills" / f"write-{kind}" / "scripts" / f"validate_{kind}.py"
    return subprocess.run(
        [sys.executable, str(script), str(path), *args],
        capture_output=True,
        text=True,
    )


def frontmatter(kind: str) -> str:
    return (
        f"---\ndate: 2026-07-27\nauthor: test-agent\ntopic: exports\nstage: {kind}\n"
        "status: reference\nrisk_profile: high\nreadiness: ready\n---\n"
    )


def test_high_risk_spec_accepts_combined_prose_and_code_free_acceptance(tmp_path: Path) -> None:
    path = tmp_path / "exports-spec.md"
    path.write_text(frontmatter("spec") + SPEC_BODY, encoding="utf-8")

    result = run_validator("spec", path, "--strict-filename")

    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.strip() == f"PASS: {path}"
    assert result.stderr == ""


@pytest.mark.parametrize("kind", ["spec", "plan"])
def test_legacy_metadata_defaults_and_quoted_scalars(kind: str, tmp_path: Path) -> None:
    path = tmp_path / f"exports-{kind}.md"
    path.write_text(
        f"---\ndate: '2026-07-27'  # archived by the project\ntopic: exports\n"
        f'stage: "{kind}"\nstatus: reference\n---\n\n'
        "An export is published once per request key. Observe the destination after a retry.",
        encoding="utf-8",
    )

    result = run_validator(kind, path)

    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("kind", ["spec", "plan"])
@pytest.mark.parametrize(
    ("before", "after", "diagnostic"),
    [
        ("date: 2026-07-27", "date: 2026-02-31", "'date' must match YYYY-MM-DD"),
        ("date: 2026-07-27", "date: YYYY-MM-DD", "'date' must match YYYY-MM-DD"),
        ("author: test-agent\n", "", "Missing required frontmatter key: author"),
        ("author: test-agent", "author: <agent>", "'author' must name the producing agent"),
        ("topic: exports", "topic exports", "Invalid frontmatter line"),
        ("topic: exports", "topic: Export Example", "'topic' must be kebab-case"),
        ("status: reference", "status: reference\nstatus: draft", "Duplicate frontmatter key: status"),
        ("status: reference", 'status: "draft', "Invalid frontmatter line"),
        ("status: reference", "status:", "Missing required frontmatter key: status"),
        ("status: reference", "status: null", "Missing required frontmatter key: status"),
        ("risk_profile: high", "risk_profile: complex", "'risk_profile' must be 'routine' or 'high'"),
        ("readiness: ready", "readiness: pending", "'readiness' must be 'draft' or 'ready'"),
    ],
)
def test_malformed_metadata_fails_through_cli(
    kind: str, before: str, after: str, diagnostic: str, tmp_path: Path
) -> None:
    path = tmp_path / f"exports-{kind}.md"
    path.write_text(frontmatter(kind).replace(before, after) + SPEC_BODY, encoding="utf-8")

    result = run_validator(kind, path)

    assert result.returncode == 1
    assert diagnostic in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("kind", ["spec", "plan"])
def test_legacy_metadata_rejects_an_explicit_empty_author(kind: str, tmp_path: Path) -> None:
    path = tmp_path / f"exports-{kind}.md"
    path.write_text(
        f"---\ndate: 2026-07-27\nauthor:\ntopic: exports\nstage: {kind}\nstatus: draft\n---\n"
        + SPEC_BODY,
        encoding="utf-8",
    )

    result = run_validator(kind, path)

    assert result.returncode == 1
    assert "Missing required frontmatter key: author" in result.stdout


@pytest.mark.parametrize("kind", ["spec", "plan"])
def test_stage_must_match_an_explicit_override(kind: str, tmp_path: Path) -> None:
    path = tmp_path / f"exports-{kind}.md"
    path.write_text(frontmatter(kind).replace(f"stage: {kind}", "stage: review") + SPEC_BODY)

    invalid = run_validator(kind, path)
    valid = run_validator(kind, path, "--expected-stage", "review")

    assert invalid.returncode == 1
    assert f"'stage' must be '{kind}'" in invalid.stdout
    assert valid.returncode == 0, valid.stdout + valid.stderr


@pytest.mark.parametrize("kind", ["spec", "plan"])
@pytest.mark.parametrize(
    ("contents", "diagnostic"),
    [
        (b"", "Missing YAML frontmatter"),
        (b"Unrelated notes without metadata.", "Missing YAML frontmatter"),
        (b"\xff\xfe", "Cannot read Markdown file"),
    ],
)
def test_non_documents_fail_without_traceback(
    kind: str, contents: bytes, diagnostic: str, tmp_path: Path
) -> None:
    path = tmp_path / f"exports-{kind}.md"
    path.write_bytes(contents)

    result = run_validator(kind, path)

    assert result.returncode == 1
    assert diagnostic in result.stdout
    assert result.stderr == ""


@pytest.mark.parametrize("kind", ["spec", "plan"])
def test_metadata_without_a_body_is_not_a_document(kind: str, tmp_path: Path) -> None:
    path = tmp_path / f"exports-{kind}.md"
    path.write_text(frontmatter(kind) + "\n \t\n", encoding="utf-8")

    result = run_validator(kind, path)

    assert result.returncode == 1
    assert "Document body is empty" in result.stdout


@pytest.mark.parametrize("kind", ["spec", "plan"])
def test_filename_guard_remains_opt_in(kind: str, tmp_path: Path) -> None:
    path = tmp_path / "exports.md"
    path.write_text(frontmatter(kind) + SPEC_BODY, encoding="utf-8")

    valid = run_validator(kind, path)
    invalid = run_validator(kind, path, "--strict-filename")

    assert valid.returncode == 0, valid.stdout + valid.stderr
    assert invalid.returncode == 1
    assert f"Filename must end with '-{kind}.md'" in invalid.stdout


def test_repeated_references_and_fenced_examples_are_not_declarations(tmp_path: Path) -> None:
    path = tmp_path / "exports-spec.md"
    path.write_text(
        frontmatter("spec") + SPEC_BODY
        + "\n- **SC-01 — Deduplication:** A retry returns the same export.\n"
        "  - Test SC-01 with a dropped connection.\n"
        "- The retention period comes from the workspace setting.\n"
        "\n### Failure example\n\n"
        "- **EV-NEG-01 (SC-01):** A failed publication leaves no partial export.\n"
        "\n~~~markdown\n- SC-01: Documentation example.\n~~~\n",
        encoding="utf-8",
    )

    result = run_validator("spec", path)

    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(
    ("first", "second", "identifier"),
    [
        (
            "- **SC-01 — Deduplication:** A retry returns the same export.",
            "### SC-01: Publish under the same key",
            "SC-01",
        ),
        ("| EV-REC-01 | Resume a cancelled publication. |", "- EV-REC-01: Repeat.", "EV-REC-01"),
    ],
)
def test_duplicate_declarations_fail_independent_of_section_labels(
    first: str, second: str, identifier: str, tmp_path: Path
) -> None:
    path = tmp_path / "exports-spec.md"
    path.write_text(
        frontmatter("spec") + SPEC_BODY + f"\n{first}\n\n{second}\n", encoding="utf-8"
    )

    result = run_validator("spec", path)

    assert result.returncode == 1
    assert f"duplicate contract ID {identifier}" in result.stdout
