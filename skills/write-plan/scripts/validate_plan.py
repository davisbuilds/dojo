#!/usr/bin/env python3
"""Check saved plan metadata and explicit references."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import re
import subprocess
import sys
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---[ \t]*\n(.*?)^---[ \t]*(?:\n|\Z)", re.MULTILINE | re.DOTALL)
METADATA_KEY_RE = re.compile(r"([A-Za-z_][\w-]*):[ \t]*(.*)")
QUOTED_VALUE_RE = re.compile(r"""(?:"([^"]*)"|'([^']*)')(?:[ \t]+#.*)?""")
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
TOPIC_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
CONTRACT_ID = r"(?:SC-[0-9]{2,}|EV-(?:NEG|REC|CON|LEG)-[0-9]{2,})"
CONTRACT_DECLARATION_RE = re.compile(
    rf"^(?P<heading> {{0,3}}#{{1,6}}|[ \t]*(?:[-+*]|[0-9]+[.)]))[ \t]+"
    rf"[*_`]*(?P<identifier>{CONTRACT_ID})[*_`]*"
    r"(?P<label>:|[ \t]+(?:[-–—][ \t]|\([^)]*\):))?[ \t]*(?P<rest>.*)$",
    re.MULTILINE,
)
CONTRACT_TABLE_ID_RE = re.compile(
    rf"^[ \t]*\|[ \t]*[*_`]*({CONTRACT_ID})[*_`]*[ \t]*\|", re.MULTILINE
)

HEADING_RE = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+)$", re.MULTILINE)
TASK_HEADING_RE = re.compile(r"Task ([0-9]+):")
TASK_REFERENCE_RE = re.compile(r"\bTask ([0-9]+)\b")
MODIFY_FILE_RE = re.compile(
    r"^[ \t]*[-*+][ \t]+Modify(?:[ \t]*\([^)]*\))?:[ \t]*"
    r"(`[^`]+`(?:[ \t]*,[ \t]*`[^`]+`)*)",
    re.IGNORECASE,
)
INLINE_CODE_RE = re.compile(r"`([^`]+)`")


def scalar_value(raw: str) -> str | None:
    if raw.startswith(("'", '"')):
        match = QUOTED_VALUE_RE.fullmatch(raw)
        if match is None:
            return None
        return next(value for value in match.groups() if value is not None).strip()
    value = re.split(r"(?:^|[ \t]+)#", raw, maxsplit=1)[0].rstrip()
    if value.startswith(("[", "{", ">", "|")) or re.search(r":(?:[ \t]|$)", value):
        return None
    if value.lower() in {"null", "~"}:
        return ""
    return value


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, list[str]]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text, ["Missing YAML frontmatter block at top of file"]

    parsed: dict[str, str] = {}
    errors: list[str] = []
    for line in match.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        entry = METADATA_KEY_RE.fullmatch(line)
        value = scalar_value(entry[2].strip()) if entry else None
        if entry is None or value is None:
            errors.append(f"Invalid frontmatter line (expected key: value): {line}")
            continue
        key = entry[1]
        if key in parsed:
            errors.append(f"Duplicate frontmatter key: {key}")
            continue
        parsed[key] = value
    return parsed, text[match.end() :], errors


def validate_frontmatter(
    frontmatter: dict[str, str], expected_stage: str, strict_filename: bool, path: Path
) -> list[str]:
    required = ["date", "topic", "stage", "status"]
    if frontmatter.keys() & {"author", "risk_profile", "readiness"}:
        required.append("author")
    errors = [
        f"Missing required frontmatter key: {key}" for key in required if not frontmatter.get(key)
    ]

    if frontmatter.get("author") == "<agent>":
        errors.append("Frontmatter 'author' must name the producing agent")

    date_value = frontmatter.get("date")
    if date_value:
        try:
            if not DATE_RE.fullmatch(date_value):
                raise ValueError
            date.fromisoformat(date_value)
        except ValueError:
            errors.append("Frontmatter 'date' must match YYYY-MM-DD and be a valid calendar date")

    topic = frontmatter.get("topic")
    if topic and not TOPIC_RE.fullmatch(topic):
        errors.append("Frontmatter 'topic' must be kebab-case")

    stage = frontmatter.get("stage")
    if stage and stage != expected_stage:
        errors.append(f"Frontmatter 'stage' must be '{expected_stage}', found '{stage}'")

    if frontmatter.get("risk_profile", "routine") not in {"routine", "high"}:
        errors.append("Frontmatter 'risk_profile' must be 'routine' or 'high'")
    if frontmatter.get("readiness", "draft") not in {"draft", "ready"}:
        errors.append("Frontmatter 'readiness' must be 'draft' or 'ready'")

    if strict_filename and not path.name.endswith("-plan.md"):
        errors.append("Filename must end with '-plan.md' in strict mode")

    return errors


def markdown_outside_examples(body: str) -> str:
    lines: list[str] = []
    fence = ""
    for line in re.sub(r"<!--.*?-->", "", body, flags=re.DOTALL).splitlines():
        marker = FENCE_RE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
        elif marker:
            fence = marker[1]
        else:
            lines.append(line)
    return "\n".join(lines)


def declared_contract_ids(body: str) -> list[str]:
    return [
        match["identifier"]
        for match in CONTRACT_DECLARATION_RE.finditer(body)
        if match["label"] or (match["heading"].lstrip().startswith("#") and not match["rest"])
    ] + CONTRACT_TABLE_ID_RE.findall(body)


def discover_repo_root(path: Path) -> Path:
    """Find the target artifact's Git root, falling back to the caller's cwd."""
    start = path if path.is_dir() else path.parent
    try:
        proc = subprocess.run(
            ["git", "-C", str(start), "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        proc = None
    if proc is not None and proc.returncode == 0 and proc.stdout.strip():
        return Path(proc.stdout.strip()).resolve()
    try:
        return Path.cwd().resolve()
    except FileNotFoundError:
        return start.resolve()


def resolve_repo_path(raw: str, repo_root: Path) -> Path | None:
    candidate = Path(raw)
    if not candidate.parts or candidate.is_absolute() or ".." in candidate.parts:
        return None
    try:
        resolved = (repo_root / candidate).resolve()
        resolved.relative_to(repo_root)
    except (OSError, RuntimeError, ValueError):
        return None
    return resolved


def reference_sections(body: str) -> tuple[list[tuple[int, str]], list[str]]:
    tasks: list[tuple[int, str]] = []
    traceability: list[str] = []
    headings = list(HEADING_RE.finditer(body))
    for index, heading in enumerate(headings):
        level = len(heading[1])
        number = TASK_HEADING_RE.match(heading[2])
        if number:
            end = len(body)
            for following in headings[index + 1 :]:
                if len(following[1]) <= level or TASK_HEADING_RE.match(following[2]):
                    end = following.start()
                    break
            tasks.append((int(number[1]), body[heading.end() : end]))
        elif heading[2].rstrip("# ").casefold() == "traceability":
            end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
            section = body[heading.end() : end]
            traceability.extend(line for line in section.splitlines() if line.lstrip().startswith("|"))
    return tasks, traceability


def field_body(section: str, field: str) -> str:
    pattern = (
        rf"^ {{0,3}}\*\*{field}:?\*\*:?[ \t]*(.*?)"
        r"(?=^ {0,3}(?:\*\*[^*\n]+\*\*|#{1,6}[ \t]+)|\Z)"
    )
    return "\n".join(match[1] for match in re.finditer(pattern, section, re.MULTILINE | re.DOTALL))


def task_reference_errors(
    tasks: list[tuple[int, str]], traceability: list[str], repo_root: Path | None, path: Path
) -> list[str]:
    counts = Counter(number for number, _ in tasks)
    errors = [
        f"Plan has duplicate task number Task {number}" for number, count in counts.items() if count > 1
    ]
    for number, section in tasks:
        for dependency in TASK_REFERENCE_RE.findall(field_body(section, "Dependencies")):
            if int(dependency) not in counts:
                errors.append(f"Task {number}: unknown dependency Task {dependency}")

        for line in field_body(section, "Files").splitlines():
            modify = MODIFY_FILE_RE.match(line)
            if not modify:
                continue
            for raw in INLINE_CODE_RE.findall(modify[1]):
                if repo_root is None:
                    repo_root = discover_repo_root(path)
                target = resolve_repo_path(raw, repo_root)
                if target is None:
                    errors.append(f"Task {number}: invalid repository path: {raw}")
                elif not target.exists():
                    errors.append(f"Task {number}: missing modified file: {raw}")

    for row in traceability:
        cells = row.strip()[1:].split("|")
        if len(cells) < 2:
            continue
        for number in TASK_REFERENCE_RE.findall(cells[1]):
            if int(number) not in counts:
                errors.append(f"Plan traceability references unknown Task {number}")
    return errors


def linked_spec_errors(
    frontmatter: dict[str, str], traceability: list[str], repo_root: Path
) -> list[str]:
    spec_value = frontmatter["spec"]
    spec_path = resolve_repo_path(spec_value, repo_root)
    if spec_path is None:
        return ["Plan frontmatter 'spec' must be repository-relative and point to a Markdown spec"]
    if not spec_path.exists():
        return [f"Plan linked spec does not exist: {spec_value}"]
    if spec_path.suffix.lower() != ".md" or not spec_path.is_file():
        return [f"Plan linked spec must be a Markdown file: {spec_value}"]
    try:
        raw = spec_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return [f"Cannot read linked spec {spec_value}: {error}"]
    linked, body, errors = parse_frontmatter(raw)
    if errors:
        return [f"Plan linked spec has invalid frontmatter: {spec_value}", *errors]
    if linked.get("stage", "spec") != "spec":
        return [f"Plan linked spec has stage other than 'spec': {spec_value}"]
    if not body.strip():
        return [f"Plan linked spec has an empty body: {spec_value}"]

    linked_risk = linked.get("risk_profile", "routine")
    linked_readiness = linked.get("readiness", "draft")
    if linked_risk not in {"routine", "high"}:
        errors.append(f"Plan linked spec has invalid risk_profile: {spec_value}")
    if linked_readiness not in {"draft", "ready"}:
        errors.append(f"Plan linked spec has invalid readiness: {spec_value}")
    if frontmatter.get("risk_profile") == "high" and frontmatter.get("readiness") == "ready":
        if linked_risk != "high":
            errors.append("High-risk ready plan requires linked spec with risk_profile: high")
        if linked_readiness != "ready":
            errors.append("High-risk ready plan requires linked spec with readiness: ready")

    declarations = Counter(declared_contract_ids(markdown_outside_examples(body)))
    for identifier, count in declarations.items():
        if count > 1:
            errors.append(f"Plan linked spec has duplicate contract ID {identifier}: {spec_value}")
    references = set(CONTRACT_TABLE_ID_RE.findall("\n".join(traceability)))
    for identifier in sorted(references - declarations.keys()):
        errors.append(f"Plan references unknown linked spec ID {identifier}")
    return errors


def validate_file(
    path: Path, expected_stage: str, strict_filename: bool, repo_root: Path | None = None
) -> list[str]:
    if not path.exists():
        return [f"File not found: {path}"]
    if path.suffix.lower() != ".md":
        return [f"Not a markdown file: {path}"]

    if not path.is_file():
        return [f"Not a Markdown document: {path}"]

    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        return [f"Cannot read Markdown file {path}: {error}"]
    frontmatter, body, errors = parse_frontmatter(raw)
    if errors:
        return errors

    errors.extend(validate_frontmatter(frontmatter, expected_stage, strict_filename, path))
    if not body.strip():
        errors.append("Document body is empty")

    tasks, traceability = reference_sections(markdown_outside_examples(body))

    if repo_root is not None:
        repo_root = repo_root.resolve()
    if "spec" in frontmatter:
        repo_root = repo_root or discover_repo_root(path)
        errors.extend(linked_spec_errors(frontmatter, traceability, repo_root))
    errors.extend(task_reference_errors(tasks, traceability, repo_root, path))
    return errors


def iter_markdown_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(path.rglob("*.md")))
        else:
            files.append(path)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check saved plan Markdown metadata and explicit references."
    )
    parser.add_argument("paths", nargs="+", help="Markdown files or directories to scan")
    parser.add_argument(
        "--expected-stage",
        default="plan",
        help="Required frontmatter stage value (default: plan)",
    )
    parser.add_argument(
        "--strict-filename",
        action="store_true",
        help="Require filenames to end with '-plan.md'",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        help=(
            "Repository root for spec and modified-file paths. Defaults to each "
            "plan's Git root; outside Git, defaults to the current directory."
        ),
    )
    args = parser.parse_args()

    targets = iter_markdown_files([Path(p) for p in args.paths])
    if not targets:
        print("No markdown files found.")
        return 1

    repo_root = args.repo_root.resolve() if args.repo_root else None
    if repo_root is not None and not repo_root.is_dir():
        print(f"Repository root is not a directory: {repo_root}")
        return 1

    has_errors = False
    for target in targets:
        errors = validate_file(
            target,
            args.expected_stage,
            args.strict_filename,
            repo_root,
        )
        if errors:
            has_errors = True
            print(f"FAIL: {target}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS: {target}")

    return 1 if has_errors else 0


if __name__ == "__main__":
    sys.exit(main())
