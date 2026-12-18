#!/bin/sh
""":"
if command -v python >/dev/null 2>&1; then
    exec python "$0" "$@"
fi
exec python3 "$0" "$@"
":"""
"""Opt-in shared-fragment composition for SKILL.md files.

A skill opts in by placing an include directive in its SKILL.md body:

    <!-- INCLUDE: fragment-name -->

On generation, the directive plus any previously generated block (through the
matching closing marker) is replaced with:

    <!-- INCLUDE: fragment-name -->
    <!-- AUTO-GENERATED from skills/_fragments/fragment-name.md — do not edit -->
    <fragment body>
    <!-- /INCLUDE: fragment-name -->

Markers must each sit alone on a line. An opening marker followed by the
AUTO-GENERATED header starts a generated block that ends at the first closing
marker with the same name; any other opening marker is a bare directive, and
only that line is replaced. Generation fails, writing nothing for that skill,
on an unclosed generated block, on a marker nested inside a generated block,
and on a closing marker outside any generated block.

Generation is deterministic and idempotent: running it twice produces no diff.
Skills with no INCLUDE marker are left byte-for-byte unchanged.

Usage:
    gen_skill_docs.py            # expand all opted-in skills, writing changes
    gen_skill_docs.py --check    # exit non-zero if any opted-in skill is stale
"""

import argparse
import re
import sys
from pathlib import Path

FRAGMENTS_DIRNAME = "_fragments"

NAME_PATTERN = r"(?:rules/)?[a-z0-9][a-z0-9-]*"
OPEN_RE = re.compile(rf"<!-- INCLUDE: (?P<name>{NAME_PATTERN}) -->")
CLOSE_RE = re.compile(rf"<!-- /INCLUDE: (?P<name>{NAME_PATTERN}) -->")
GENERATED_HEADER_PREFIX = "<!-- AUTO-GENERATED from "


class CompositionError(ValueError):
    pass


def resolve_source(name: str, skills_root: Path, repo_root: Path) -> tuple[Path, str]:
    """Resolve an include name to (path, display-label)."""
    if name.startswith("rules/"):
        path = repo_root / f"{name}.md"
        return path, f"{name}.md"
    path = skills_root / FRAGMENTS_DIRNAME / f"{name}.md"
    try:
        label = str(path.relative_to(repo_root))
    except ValueError:
        label = f"skills/{FRAGMENTS_DIRNAME}/{name}.md"
    return path, label


def load_fragment(name: str, skills_root: Path, repo_root: Path) -> tuple[str, str]:
    path, label = resolve_source(name, skills_root, repo_root)
    if not path.exists():
        raise FileNotFoundError(f"fragment not found: {path}")
    return path.read_text(encoding="utf-8").strip("\n"), label


def compose_block(name: str, skills_root: Path, repo_root: Path) -> str:
    body, label = load_fragment(name, skills_root, repo_root)
    return (
        f"<!-- INCLUDE: {name} -->\n"
        f"<!-- AUTO-GENERATED from {label} — do not edit -->\n"
        f"{body}\n"
        f"<!-- /INCLUDE: {name} -->"
    )


def marker_text(line: str) -> str:
    return line.removesuffix("\r")


def find_block_end(lines: list[str], start: int, name: str) -> int:
    for index in range(start + 2, len(lines)):
        content = marker_text(lines[index])
        closing = CLOSE_RE.fullmatch(content)
        if closing and closing["name"] == name:
            return index
        if closing or OPEN_RE.fullmatch(content):
            raise CompositionError(
                f"nested marker {content!r} at line {index + 1} inside generated block "
                f"'<!-- INCLUDE: {name} -->' opened at line {start + 1}"
            )
    raise CompositionError(
        f"unclosed generated block '<!-- INCLUDE: {name} -->' at line {start + 1}: "
        f"no '<!-- /INCLUDE: {name} -->' before end of file"
    )


def expand(text: str, skills_root: Path, repo_root: Path) -> str:
    lines = text.split("\n")
    out: list[str] = []
    index = 0
    while index < len(lines):
        content = marker_text(lines[index])
        opening = OPEN_RE.fullmatch(content)
        if opening:
            name = opening["name"]
            end = index
            if index + 1 < len(lines) and lines[index + 1].startswith(GENERATED_HEADER_PREFIX):
                end = find_block_end(lines, index, name)
            carriage_return = "\r" if lines[end].endswith("\r") else ""
            out.append(compose_block(name, skills_root, repo_root) + carriage_return)
            index = end + 1
            continue
        closing = CLOSE_RE.fullmatch(content)
        if closing:
            raise CompositionError(
                f"orphan closing marker '<!-- /INCLUDE: {closing['name']} -->' at line {index + 1}"
            )
        out.append(lines[index])
        index += 1
    return "\n".join(out)


def has_directive(text: str) -> bool:
    return any(
        OPEN_RE.fullmatch(marker_text(line)) or CLOSE_RE.fullmatch(marker_text(line))
        for line in text.split("\n")
    )


def iter_skill_mds(skills_root: Path):
    for skill_md in sorted(skills_root.glob("*/SKILL.md")):
        yield skill_md


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skills-root", default="skills", help="Path to skills directory (default: skills)")
    parser.add_argument("--check", action="store_true", help="Report drift without writing; exit 1 if stale")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[1]
    skills_root = Path(args.skills_root)
    if not skills_root.is_absolute():
        skills_root = (repo_root / skills_root).resolve()

    if not skills_root.is_dir():
        print(f"Skills root not found: {skills_root}", file=sys.stderr)
        return 1

    stale: list[str] = []
    written: list[str] = []

    for skill_md in iter_skill_mds(skills_root):
        original = skill_md.read_text(encoding="utf-8")
        if not has_directive(original):
            continue
        try:
            expanded = expand(original, skills_root, repo_root)
        except (FileNotFoundError, CompositionError) as exc:
            print(f"ERROR: {skill_md.parent.name}: {exc}", file=sys.stderr)
            return 1

        if expanded == original:
            continue
        if args.check:
            stale.append(skill_md.parent.name)
        else:
            skill_md.write_text(expanded, encoding="utf-8")
            written.append(skill_md.parent.name)

    if args.check:
        if stale:
            print("Stale composed SKILL.md (run scripts/gen_skill_docs.py):", file=sys.stderr)
            for name in stale:
                print(f"  - {name}", file=sys.stderr)
            return 1
        print("All opted-in skills are up to date.")
        return 0

    if written:
        print(f"Regenerated {len(written)} skill(s): {', '.join(written)}")
    else:
        print("No changes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
