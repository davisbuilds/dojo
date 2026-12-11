#!/usr/bin/env python3
"""Check saved spec metadata and explicit identifiers."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import re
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

    if strict_filename and not path.name.endswith("-spec.md"):
        errors.append("Filename must end with '-spec.md' in strict mode")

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


def validate_file(path: Path, expected_stage: str, strict_filename: bool) -> list[str]:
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
    for identifier, count in Counter(declared_contract_ids(markdown_outside_examples(body))).items():
        if count > 1:
            errors.append(f"Spec has duplicate contract ID {identifier}")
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
        description="Check saved spec Markdown metadata and explicit identifiers."
    )
    parser.add_argument("paths", nargs="+", help="Markdown files or directories to scan")
    parser.add_argument(
        "--expected-stage",
        default="spec",
        help="Required frontmatter stage value (default: spec)",
    )
    parser.add_argument(
        "--strict-filename",
        action="store_true",
        help="Require filenames to end with '-spec.md'",
    )
    args = parser.parse_args()

    targets = iter_markdown_files([Path(p) for p in args.paths])
    if not targets:
        print("No markdown files found.")
        return 1

    has_errors = False
    for target in targets:
        errors = validate_file(target, args.expected_stage, args.strict_filename)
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
