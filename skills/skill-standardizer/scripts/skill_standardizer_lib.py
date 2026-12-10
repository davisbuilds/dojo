#!/usr/bin/env python3
"""Shared helpers for the skill-standardizer scripts."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
from typing import Any

import backup_policy

AGENTS_HOME_ENV = "AGENTS_HOME"
CODEX_HOME_ENV = "CODEX_HOME"
CLAUDE_HOME_ENV = "CLAUDE_HOME"
GEMINI_HOME_ENV = "GEMINI_HOME"

IGNORE_NAMES = {".DS_Store", "__pycache__", ".git", ".pytest_cache"}
IGNORE_FILE_SUFFIXES = {".pyc", ".pyo"}
# Directories another tool owns and deliberately keeps in a skills root. They are
# not skills and never will be, but we cannot rename them to the `_` non-skill
# convention. Keyed by root kind so the exemption cannot leak into other roots.
KNOWN_NON_SKILL_DIRS = {
    "global-codex": {"codex-primary-runtime"},
    # Claude Code's cache of account-synced skills, held in per-account buckets.
    "global-claude": {"synced"},
}
EXCLUSIVE_GLOBAL_PLACEMENT = {"skill-installer": "global-claude"}
DEPRECATED_SKILL_REPLACEMENTS = {
    "error-handling-review": "local-review",
    "type-design-review": "local-review",
    "agent-native-architecture": "agent-native-design",
    "json-canvas": "obsidian",
    "obsidian-markdown": "obsidian",
    "obsidian-bases": "obsidian",
    "obsidian-canvas": "obsidian",
    "imagegen": "gpt-imagen",
    "create-cli": "cli-design",
}
# Same grammar and precedence as skills/skill-evals/scripts/check_skill_versions.py.
# Duplicated because this skill installs on its own and runs stdlib-only.
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)\."
    r"(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*))*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)
# A top-level bare `version` key; quoted keys are read by _read_quoted. YAML
# allows spaces, not tabs, before the colon. Indented lines belong to a nested mapping.
VERSION_KEY_RE = re.compile(r"^version *:(.*)$")
KEY_COLON_RE = re.compile(r"^ *:(.*)$")
# YAML double-quoted escapes that stay on one line: a single character, or a hex
# code point of fixed width.
YAML_ESCAPES = {
    "0": "\0", "a": "\a", "b": "\b", "t": "\t", "\t": "\t", "n": "\n", "v": "\v",
    "f": "\f", "r": "\r", "e": "\x1b", " ": " ", '"': '"', "/": "/", "\\": "\\",
    "N": "\x85", "_": "\xa0", "L": chr(0x2028), "P": chr(0x2029),
}
YAML_HEX_ESCAPE_WIDTHS = {"x": 2, "u": 4, "U": 8}
HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


@dataclass
class RootSpec:
    path: Path
    kind: str
    label: str
    exists: bool
    global_kinds: tuple[str, ...] = ()


@dataclass
class SkillEntry:
    name: str
    path: Path
    resolved_path: Path
    is_symlink: bool
    link_target: str | None
    dir_hash: str
    # As declared in SKILL.md frontmatter; None when absent. Not validated here.
    version: str | None = None


@dataclass
class RootInventory:
    root: RootSpec
    skills: dict[str, SkillEntry]
    invalid_entries: list[str]


@dataclass
class Context:
    canonical_root: Path | None
    roots: list[RootSpec]


def _expand(path: str | Path) -> Path:
    return Path(path).expanduser().resolve()


def _expand_nofollow(path: str | Path) -> Path:
    """Absolute path to the entry *itself*, without following a final symlink.

    `_expand` resolves, which is right for reading a skill's contents and wrong
    for acting on the entry at a path. A skills root is a symlink farm: resolving
    `~/.claude/skills/foo` yields `~/.agents/skills/foo`, so a backup of the
    "destination" would move the real skill out of the primary root instead of
    the link pointing at it, and a dangling link resolves to a path that does not
    exist at all -- which is why removing one silently did nothing.

    `os.path.abspath` normalizes lexically and never touches the filesystem.
    """
    return Path(os.path.abspath(Path(path).expanduser()))


def _normalize_skills_root(path: str | Path) -> Path:
    candidate = _expand(path)
    if (candidate / "skills").is_dir():
        return (candidate / "skills").resolve()
    return candidate


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def discover_repo_root(start: Path) -> Path | None:
    current = start.resolve()
    for probe in [current, *current.parents]:
        has_skills = (probe / "skills").is_dir()
        has_marker = (probe / "AGENTS.md").is_file() or (probe / "skills.json").is_file()
        if has_skills and has_marker:
            return probe
    return None


def global_roots() -> dict[str, Path]:
    agents_home = Path(os.environ.get(AGENTS_HOME_ENV, "~/.agents")).expanduser()
    codex_home = Path(os.environ.get(CODEX_HOME_ENV, "~/.codex")).expanduser()
    claude_home = Path(os.environ.get(CLAUDE_HOME_ENV, "~/.claude")).expanduser()
    gemini_home = Path(os.environ.get(GEMINI_HOME_ENV, "~/.gemini")).expanduser()
    return {
        "global-agents": (agents_home / "skills").resolve(),
        "global-codex": (codex_home / "skills").resolve(),
        "global-claude": (claude_home / "skills").resolve(),
        "global-gemini": (gemini_home / "config" / "skills").resolve(),
    }


def is_plugin_cache_path(path: Path) -> bool:
    needle = "/.claude/plugins/cache"
    return needle in str(path)


def _classify_root(path: Path, canonical_root: Path | None, globals_map: dict[str, Path]) -> tuple[str, str]:
    if canonical_root and path == canonical_root:
        return "canonical", "canonical"
    for kind, root in globals_map.items():
        if path == root:
            return kind, kind
    if is_plugin_cache_path(path):
        return "plugin-cache", "plugin-cache"
    return "local", "local"


def _unique_paths(paths: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    ordered: list[Path] = []
    for path in paths:
        if path in seen:
            continue
        seen.add(path)
        ordered.append(path)
    return ordered


def resolve_context(
    canonical_root_arg: str | None,
    root_args: list[str] | None,
    include_plugin_caches: bool,
) -> Context:
    cwd = Path.cwd().resolve()
    repo_root = discover_repo_root(cwd)

    canonical_root: Path | None = None
    if canonical_root_arg:
        canonical_root = _normalize_skills_root(canonical_root_arg)
    elif repo_root:
        canonical_root = (repo_root / "skills").resolve()

    globals_map = global_roots()
    roots: list[Path] = []
    if canonical_root:
        roots.append(canonical_root)
    roots.extend(globals_map.values())

    cwd_skills = (cwd / "skills").resolve()
    if cwd_skills.is_dir() and cwd_skills not in roots:
        roots.append(cwd_skills)

    for root_arg in root_args or []:
        roots.append(_normalize_skills_root(root_arg))

    specs: list[RootSpec] = []
    for path in _unique_paths(roots):
        kind, label = _classify_root(path, canonical_root, globals_map)
        if kind == "plugin-cache" and not include_plugin_caches:
            continue
        exists = path.exists() and path.is_dir()
        global_kinds = tuple(global_kind for global_kind, root in globals_map.items() if root == path)
        specs.append(RootSpec(
            path=path, kind=kind, label=label, exists=exists, global_kinds=global_kinds,
        ))

    return Context(canonical_root=canonical_root, roots=specs)


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def hash_directory(path: Path) -> str:
    digest = hashlib.sha256()
    root = path.resolve()

    for current, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)
        dirnames[:] = [
            name
            for name in sorted(dirnames)
            if name not in IGNORE_NAMES and not name.startswith(".")
        ]
        for name in sorted(filenames):
            if name in IGNORE_NAMES or Path(name).suffix in IGNORE_FILE_SUFFIXES:
                continue
            file_path = current_path / name
            rel_path = file_path.relative_to(root).as_posix()
            if file_path.is_symlink():
                target = os.readlink(file_path)
                digest.update(f"L:{rel_path}:{target}\n".encode("utf-8"))
                continue
            digest.update(f"F:{rel_path}:".encode("utf-8"))
            digest.update(_hash_file(file_path).encode("utf-8"))
            digest.update(b"\n")
    return digest.hexdigest()


def _read_quoted(text: str) -> tuple[str, str] | None:
    """Split a quoted YAML scalar at the start of `text` from the rest of the line.

    Returns the scalar's value and what follows its closing quote. Single quotes
    read `''` as `'`; double quotes decode escapes. None when the scalar does not
    close on this line or an escape is malformed. An escape naming a surrogate or
    a code point past U+10FFFF is malformed too: chr() refuses the latter, and a
    lone surrogate cannot be printed in the report.
    """
    quote = text[:1]
    if quote not in ("'", '"'):
        return None
    chars: list[str] = []
    i = 1
    while i < len(text):
        char = text[i]
        if char == quote and quote == "'" and text[i + 1:i + 2] == "'":
            chars.append("'")
            i += 2
        elif char == quote:
            return "".join(chars), text[i + 1:]
        elif char == "\\" and quote == '"':
            code = text[i + 1:i + 2]
            width = YAML_HEX_ESCAPE_WIDTHS.get(code, 0)
            digits = text[i + 2:i + 2 + width]
            if code in YAML_ESCAPES:
                chars.append(YAML_ESCAPES[code])
            # Checked by hand: int(..., 16) also accepts underscores and spaces.
            elif width and len(digits) == width and HEX_DIGITS.issuperset(digits):
                point = int(digits, 16)
                if point > 0x10FFFF or 0xD800 <= point <= 0xDFFF:
                    return None
                chars.append(chr(point))
            else:
                return None
            i += 2 + width
        else:
            chars.append(char)
            i += 1
    return None


def _version_key_value(line: str) -> str | None:
    """The text after the colon of a top-level `version` key, or None for any other line."""
    if line[:1] in ("'", '"'):
        key = _read_quoted(line)
        match = KEY_COLON_RE.match(key[1]) if key and key[0] == "version" else None
    else:
        match = VERSION_KEY_RE.match(line)
    return match.group(1) if match else None


def read_skill_version(skill_md: Path) -> str | None:
    """The top-level frontmatter `version` of a SKILL.md as written, or None when absent.

    A line reader rather than YAML, since this skill runs without third-party
    packages. It reads the key bare or quoted, reads a quoted value as a
    single-line YAML scalar, strips trailing comments as YAML would, and leaves
    anything else verbatim, so a malformed value is reported rather than guessed.
    """
    try:
        lines = skill_md.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return None
    if not lines or lines[0].rstrip() != "---":
        return None
    version: str | None = None
    for line in lines[1:]:
        if line.rstrip() == "---":
            return version
        value = _version_key_value(line)
        if value is None:
            continue
        value = value.strip()
        quoted = _read_quoted(value)
        # Only spaces, then optionally a comment, may follow a closing quote;
        # PyYAML rejects anything else, tabs included.
        if quoted and quoted[1].lstrip(" ")[:1] in ("", "#"):
            value = quoted[0].strip()
        else:
            value = value.split(" #", 1)[0].strip()
        version = None if value in ("", "~", "null") else value
    return None


def _numeric_key(digits: str) -> tuple[int, str]:
    """Orders a SemVer numeric part by value, at any length.

    Not int(): it refuses strings past the interpreter's digit limit, and SemVer
    sets none. The grammar forbids leading zeros, so a longer string is larger.
    """
    # `\d` also matches non-ASCII decimal digits; map them so string order is value order.
    if not digits.isascii():
        digits = "".join(str(int(c)) for c in digits)
    return len(digits), digits


def _parse_semver(version: str | None) -> tuple[tuple[tuple[int, str], ...], tuple[str, ...]] | None:
    match = SEMVER_RE.match(version) if version else None
    if not match:
        return None
    core = tuple(_numeric_key(match.group(i)) for i in (1, 2, 3))
    return core, tuple(match.group(4).split(".")) if match.group(4) else ()


def _compare_prerelease(left: tuple[str, ...], right: tuple[str, ...]) -> int:
    if not left or not right:
        # A release outranks any of its prereleases.
        return (not left) - (not right)
    for a, b in zip(left, right):
        if a == b:
            continue
        if a.isdigit() and b.isdigit():
            # Distinct spellings can share a value, so equal keys move on.
            a_key, b_key = _numeric_key(a), _numeric_key(b)
            if a_key == b_key:
                continue
            return -1 if a_key < b_key else 1
        if a.isdigit() or b.isdigit():
            return -1 if a.isdigit() else 1
        return -1 if a < b else 1
    return (len(left) > len(right)) - (len(left) < len(right))


def version_delta(
    source_version: str | None, current_version: str | None, same_content: bool,
) -> tuple[str, str | None]:
    """Classify a copy's version against its source, with a note when needed.

    Returns `behind`, `ahead`, `equal`, `divergent`, or `unknown`. Equal
    precedence over different content is `divergent`: release-relevant changes
    must bump the version, so one side changed without a release. A missing or
    malformed version is `unknown`, never read as 0.0.0.
    """
    problems = []
    for side, version in (("source", source_version), ("current", current_version)):
        if version is None:
            problems.append(f"{side} version missing")
        elif _parse_semver(version) is None:
            problems.append(f"{side} version {version!r} is not valid SemVer")
    source, current = _parse_semver(source_version), _parse_semver(current_version)
    if problems or source is None or current is None:
        return "unknown", "; ".join(problems)
    (source_core, source_pre), (current_core, current_pre) = source, current
    if current_core != source_core:
        order = -1 if current_core < source_core else 1
    else:
        order = _compare_prerelease(current_pre, source_pre)
    if order < 0:
        return "behind", None
    if order > 0:
        return "ahead", None
    if same_content:
        return "equal", None
    return "divergent", "same version, different content"


def scan_root(root: RootSpec, ignore_dirs: set[str] | None = None) -> RootInventory:
    skills: dict[str, SkillEntry] = {}
    invalid_entries: list[str] = []
    non_skill_dirs = KNOWN_NON_SKILL_DIRS.get(root.kind, set()) | (ignore_dirs or set())

    if not root.exists:
        return RootInventory(root=root, skills=skills, invalid_entries=invalid_entries)

    for child in sorted(root.path.iterdir(), key=lambda p: p.name):
        if child.name.startswith("."):
            continue
        # Underscore-prefixed directories are deliberate non-skill support dirs
        # (e.g. skills/_fragments), not malformed skills.
        if child.name.startswith("_"):
            continue
        if child.name in IGNORE_NAMES:
            continue
        if child.name in non_skill_dirs:
            continue
        if not child.is_dir() and not child.is_symlink():
            continue

        skill_md = child / "SKILL.md"
        if not skill_md.is_file():
            invalid_entries.append(child.name)
            continue

        link_target = os.readlink(child) if child.is_symlink() else None
        resolved_path = child.resolve()
        if not resolved_path.is_dir():
            invalid_entries.append(child.name)
            continue
        skills[child.name] = SkillEntry(
            name=child.name,
            path=child,
            resolved_path=resolved_path,
            is_symlink=child.is_symlink(),
            link_target=link_target,
            dir_hash=hash_directory(resolved_path),
            version=read_skill_version(resolved_path / "SKILL.md"),
        )

    return RootInventory(root=root, skills=skills, invalid_entries=invalid_entries)


GLOBAL_ROOT_KINDS = ("global-agents", "global-codex", "global-claude", "global-gemini")


def _preferred_global_kinds() -> list[str]:
    return list(GLOBAL_ROOT_KINDS)


def _resolve_replacement(name: str) -> str:
    seen = {name}
    while name in DEPRECATED_SKILL_REPLACEMENTS:
        name = DEPRECATED_SKILL_REPLACEMENTS[name]
        if name in seen:
            break
        seen.add(name)
    return name


def _exclusive_global_kind(name: str) -> str | None:
    return EXCLUSIVE_GLOBAL_PLACEMENT.get(_resolve_replacement(name))


def preferred_global_for_skill(skill: str, inventories: list[RootInventory]) -> tuple[RootSpec, SkillEntry] | None:
    by_kind = {inv.root.kind: inv for inv in inventories}
    exclusive_kind = _exclusive_global_kind(skill)
    for kind in _preferred_global_kinds():
        inv = by_kind.get(kind)
        if not inv:
            continue
        entry = inv.skills.get(skill)
        if not entry:
            continue
        if exclusive_kind and (inv.root.global_kinds != (exclusive_kind,) or entry.is_symlink):
            continue
        return inv.root, entry
    return None


def _to_jsonable_issue(issue: dict[str, Any]) -> dict[str, Any]:
    out = dict(issue)
    for key in [
        "source",
        "dest",
        "root",
        "canonical",
        "global_root",
        "local_root",
        "deprecated_dest",
        "secondary_dest",
    ]:
        if key in out and isinstance(out[key], Path):
            out[key] = str(out[key])
    return out


def _shares_resolved_target(entry: SkillEntry, target_path: Path | None) -> bool:
    """True when `entry` already resolves to the same directory as `target_path`."""
    if target_path is None:
        return False
    return entry.resolved_path == target_path.resolve()


def _source_depends_on_dest(raw_source: Path, dest: Path) -> bool:
    """True when moving `dest` would delete or break `raw_source` or its target."""
    resolved = raw_source.resolve()
    if resolved == dest or dest in resolved.parents:
        return True
    probe = raw_source
    seen: set[Path] = set()
    while probe not in seen:
        seen.add(probe)
        if probe == dest or dest in probe.parents:
            return True
        if not probe.is_symlink():
            break
        target = Path(os.readlink(probe))
        probe = _expand_nofollow(target if target.is_absolute() else probe.parent / target)
    return False


def _replacement_source_for_root(
    replacement_skill: str,
    root: RootSpec,
    inventories: list[RootInventory],
    canonical_inventory: RootInventory | None,
    primary_global_inventory: RootInventory | None,
    local_policy: str,
    global_policy: str,
    codex_agents_dedupe: bool,
    enforce_mirror: bool,
) -> tuple[Path, bool, str] | None:
    preferred = preferred_global_for_skill(replacement_skill, inventories)
    primary_global_root = primary_global_inventory.root if primary_global_inventory else None
    primary_has_replacement = bool(
        primary_global_inventory and replacement_skill in primary_global_inventory.skills
    )

    if root.kind == "local" and local_policy == "prefer-global-link" and preferred:
        return (
            preferred[1].path,
            True,
            "Replace deprecated local skill with link to preferred global source",
        )

    prefer_link_secondary_globals = (
        root.kind.startswith("global-")
        and primary_global_root is not None
        and root.kind != primary_global_root.kind
        and (
            global_policy == "prefer-primary-link"
            or (
                codex_agents_dedupe
                and root.kind == "global-codex"
                and primary_global_root.kind == "global-agents"
            )
        )
    )
    if prefer_link_secondary_globals and primary_has_replacement:
        return (
            primary_global_root.path / replacement_skill,
            True,
            "Replace deprecated secondary global with link to preferred global source",
        )

    if canonical_inventory and replacement_skill in canonical_inventory.skills:
        return (
            canonical_inventory.skills[replacement_skill].path,
            False,
            "Replace deprecated skill with canonical copy",
        )

    if preferred:
        return (
            preferred[1].path,
            False,
            "Replace deprecated skill with preferred existing source",
        )

    return None


def build_audit_report(
    context: Context,
    local_policy: str,
    global_policy: str,
    keep_local_skills: set[str] | None,
    enforce_mirror: bool,
    codex_agents_dedupe: bool = True,
    only_existing: bool = False,
    normalize_primary: bool = False,
    selected_skills: set[str] | None = None,
    ignore_dirs: set[str] | None = None,
) -> dict[str, Any]:
    keep_local_skills = keep_local_skills or set()
    selected_skills = selected_skills or set()

    inventories = [scan_root(root, ignore_dirs) for root in context.roots]
    by_path = {inv.root.path: inv for inv in inventories}
    by_kind = {inv.root.kind: inv for inv in inventories}
    canonical_inventory = by_path.get(context.canonical_root) if context.canonical_root else None
    primary_global_inventory: RootInventory | None = None
    agents_global_inventory: RootInventory | None = by_kind.get("global-agents")
    codex_global_inventory: RootInventory | None = by_kind.get("global-codex")
    for kind in _preferred_global_kinds():
        candidate = by_kind.get(kind)
        if candidate:
            primary_global_inventory = candidate
            break

    issues: list[dict[str, Any]] = []
    actions: list[dict[str, Any]] = []
    invalid_by_root: dict[Path, set[str]] = {}

    def can_place(name: str, root: RootSpec) -> bool:
        exclusive_kind = _exclusive_global_kind(name)
        return (
            exclusive_kind is None
            or not root.global_kinds
            or (root.kind == exclusive_kind and root.global_kinds == (exclusive_kind,))
        )

    def eligible_inventories(name: str) -> list[RootInventory]:
        return [inv for inv in inventories if can_place(name, inv.root)]

    def skills_are_related(selected: str, discovered: str) -> bool:
        # One unit: a replacement and every deprecated name that resolves to it,
        # so selecting any alias keeps its sibling aliases in scope.
        return _resolve_replacement(selected) == _resolve_replacement(discovered)

    def skill_in_scope(skill: str | None) -> bool:
        if not selected_skills or skill is None:
            return True
        return any(skills_are_related(selected, skill) for selected in selected_skills)

    def add_issue(**kwargs: Any) -> None:
        if not skill_in_scope(kwargs.get("skill")):
            return
        issues.append(kwargs)

    # Names another tool owns in a root. A planned write there would move the
    # tool's directory into backups, so report the collision instead.
    reserved_by_root = {
        inv.root.path: KNOWN_NON_SKILL_DIRS.get(inv.root.kind, set()) | (ignore_dirs or set())
        for inv in inventories
    }

    def add_action(**kwargs: Any) -> bool:
        if not skill_in_scope(kwargs.get("skill")):
            return False
        dest = kwargs.get("dest")
        if isinstance(dest, Path) and dest.name in reserved_by_root.get(dest.parent, set()):
            add_issue(
                severity="warning",
                code="RESERVED_NAME_COLLISION",
                skill=kwargs.get("skill"),
                root=dest.parent,
                message="Skill name collides with a tool-owned directory; left untouched",
            )
            return False
        actions.append(kwargs)
        return True

    # --normalize-primary: promote concrete skills from secondary globals to
    # the primary global root, then relink the secondary to the primary.
    promoted_secondary_roots: dict[str, Path] = {}
    if normalize_primary and primary_global_inventory:
        primary_root = primary_global_inventory.root
        secondary_globals = [
            inv for inv in inventories
            if inv.root.kind.startswith("global-") and inv.root.kind != primary_root.kind
        ]
        for sec_inv in secondary_globals:
            for skill_name, entry in list(sec_inv.skills.items()):
                if _exclusive_global_kind(skill_name) or skill_name in promoted_secondary_roots:
                    continue
                replacement_skill = DEPRECATED_SKILL_REPLACEMENTS.get(skill_name)
                if replacement_skill and (
                    (canonical_inventory and replacement_skill in canonical_inventory.skills)
                    or preferred_global_for_skill(replacement_skill, inventories) is not None
                ):
                    continue
                primary_entry = primary_global_inventory.skills.get(skill_name)
                if primary_entry is not None and not (
                    primary_entry.is_symlink and primary_entry.resolved_path == entry.resolved_path
                ):
                    continue
                if entry.is_symlink:
                    continue
                canonical_entry = (
                    canonical_inventory.skills.get(skill_name)
                    if canonical_inventory
                    else None
                )
                canonical_drifted = (
                    canonical_entry is not None and canonical_entry.dir_hash != entry.dir_hash
                )
                if not add_action(
                    action="promote_to_primary",
                    skill=skill_name,
                    source=canonical_entry.path if canonical_entry is not None else entry.path,
                    dest=primary_root.path / skill_name,
                    secondary_dest=sec_inv.root.path / skill_name,
                    reason=(
                        f"Promote canonical copy and relink {sec_inv.root.kind} to {primary_root.kind}"
                        if canonical_drifted
                        else f"Promote concrete copy from {sec_inv.root.kind} to {primary_root.kind} and relink"
                    ),
                ):
                    continue
                promoted_secondary_roots[skill_name] = sec_inv.root.path
                add_issue(
                    severity="info",
                    code="PROMOTE_TO_PRIMARY",
                    skill=skill_name,
                    root=sec_inv.root.path,
                    global_root=primary_root.path,
                    message=f"Concrete skill in secondary global should be promoted to primary ({primary_root.kind})",
                )

    for inv in inventories:
        invalid_by_root[inv.root.path] = set(inv.invalid_entries)
        for name in inv.invalid_entries:
            # A link pointing at nothing and a directory missing its SKILL.md
            # are different faults with different repairs — recreate the link
            # against the current canonical name, versus author the file. They
            # were reported identically, under a message that is simply untrue
            # of the first: there is no directory to be missing anything. The
            # case that prompted it was a project-scoped `compact-session`
            # link pointing at a skill that exists in neither canonical nor
            # any global root.
            entry_path = inv.root.path / name
            dangling = entry_path.is_symlink() and not entry_path.exists()
            add_issue(
                severity="warning",
                code="DANGLING_SKILL_LINK" if dangling else "INVALID_SKILL_DIR",
                skill=name,
                root=inv.root.path,
                message=(
                    "Symlink does not resolve; its target no longer exists"
                    if dangling else
                    "Directory does not contain a valid SKILL.md"),
            )

    all_skill_names: set[str] = set()
    for inv in inventories:
        all_skill_names.update(inv.skills.keys())

    if selected_skills:
        discovered_names = set(all_skill_names)
        for inv in inventories:
            discovered_names.update(inv.invalid_entries)
        for skill in sorted(selected_skills):
            if not any(skills_are_related(skill, name) for name in discovered_names):
                add_issue(
                    severity="error",
                    code="SELECTED_SKILL_NOT_FOUND",
                    skill=skill,
                    message="Selected skill was not found in any scanned root",
                )

    for inv in inventories:
        if inv.root.kind.startswith("global-"):
            for name in sorted(inv.skills.keys() | invalid_by_root[inv.root.path]):
                if not can_place(name, inv.root):
                    add_issue(
                        severity="warning",
                        code="GLOBAL_PLACEMENT_CONFLICT",
                        skill=name,
                        root=inv.root.path,
                        message=(
                            f"Existing entry is outside its exclusive {_exclusive_global_kind(name)} "
                            "root or shares that root with another harness; left untouched"
                        ),
                    )

        for invalid_name in inv.invalid_entries:
            if not can_place(invalid_name, inv.root):
                continue
            invalid_dest = inv.root.path / invalid_name

            if invalid_name in DEPRECATED_SKILL_REPLACEMENTS:
                replacement_skill = DEPRECATED_SKILL_REPLACEMENTS[invalid_name]
                replacement_entry = inv.skills.get(replacement_skill)
                if replacement_entry is not None:
                    add_action(
                        action="remove_deprecated_skill",
                        skill=invalid_name,
                        source=replacement_entry.path,
                        dest=inv.root.path / replacement_skill,
                        deprecated_dest=invalid_dest,
                        reason="Remove deprecated invalid alias after canonical replacement is present",
                    )
                    continue
                replacement_source = _replacement_source_for_root(
                    replacement_skill=replacement_skill,
                    root=inv.root,
                    inventories=eligible_inventories(replacement_skill),
                    canonical_inventory=canonical_inventory,
                    primary_global_inventory=(
                        None if _exclusive_global_kind(replacement_skill) else primary_global_inventory
                    ),
                    local_policy=local_policy,
                    global_policy=global_policy,
                    codex_agents_dedupe=codex_agents_dedupe,
                    enforce_mirror=enforce_mirror,
                )
                if replacement_source is None:
                    continue
                source, use_symlink, reason = replacement_source
                add_action(
                    action="replace_deprecated_skill",
                    skill=invalid_name,
                    source=source,
                    dest=inv.root.path / replacement_skill,
                    deprecated_dest=invalid_dest,
                    link=use_symlink,
                    reason=reason,
                )
                continue

            if inv.root.kind == "local":
                if local_policy != "prefer-global-link" or invalid_name in keep_local_skills:
                    continue
                preferred = preferred_global_for_skill(invalid_name, inventories)
                if preferred is None:
                    continue
                _, global_entry = preferred
                add_action(
                    action="relink_to_global",
                    skill=invalid_name,
                    source=global_entry.path,
                    dest=invalid_dest,
                    reason="Repair invalid local skill entry with preferred global link",
                )
                continue

            if not inv.root.kind.startswith("global-"):
                continue

            is_secondary_global = (
                _exclusive_global_kind(invalid_name) is None
                and primary_global_inventory is not None
                and inv.root.kind != primary_global_inventory.root.kind
                and inv.root.kind in GLOBAL_ROOT_KINDS
            )

            # "Absent from the primary root" has to mean absent *entirely* --
            # neither a valid skill nor a broken entry. A primary entry that is
            # merely damaged is repaired by a sync_copy earlier in this same plan
            # (apply orders copies before links), so the secondary links pointing
            # at it are about to become valid and must not be removed.
            #
            # Absent entirely is different: it is the operator's expressed
            # intent. Removing six skills from ~/.agents/skills on 2026-08-12
            # left exactly these orphans behind, and resurrecting them from
            # canonical would silently undo a deliberate cut.
            primary_has_name = primary_global_inventory is not None and (
                invalid_name in primary_global_inventory.skills
                or invalid_name in primary_global_inventory.invalid_entries
                or invalid_name in promoted_secondary_roots
            )
            # Staleness is a claim about *link* topology, so it only holds where
            # the secondary roots are meant to be links. Under `mirror-copy` the
            # roots hold deliberately independent copies and absence from the
            # primary carries no intent at all, so a damaged entry there is
            # repaired from canonical exactly as it always was.
            links_to_primary = global_policy == "prefer-primary-link" or (
                codex_agents_dedupe
                and inv.root.kind == "global-codex"
                and primary_global_inventory is not None
                and primary_global_inventory.root.kind == "global-agents"
            )
            if is_secondary_global and links_to_primary and not primary_has_name:
                add_issue(
                    severity="warning",
                    code="STALE_SECONDARY_GLOBAL",
                    skill=invalid_name,
                    root=inv.root.path,
                    global_root=primary_global_inventory.root.path,
                    message="Entry names a skill absent from the primary global root",
                )
                add_action(
                    action="remove_stale_entry",
                    skill=invalid_name,
                    dest=invalid_dest,
                    reason="Drop secondary global entry whose skill is absent from the primary global root",
                )
                continue

            if (
                is_secondary_global
                and primary_global_inventory is not None
                and (
                    global_policy == "prefer-primary-link"
                    or (
                        codex_agents_dedupe
                        and inv.root.kind == "global-codex"
                        and primary_global_inventory.root.kind == "global-agents"
                    )
                )
                # Reaching here means the primary root has this name in some
                # form: either a valid skill to link to, or a damaged entry that
                # an earlier sync_copy restores. The case that used to produce a
                # link to a nonexistent path -- no primary entry at all, matched
                # on canonical alone -- is handled as stale above and never
                # arrives here.
                and (
                    invalid_name in primary_global_inventory.skills
                    or invalid_name in promoted_secondary_roots
                    or (canonical_inventory and invalid_name in canonical_inventory.skills)
                )
            ):
                add_action(
                    action="relink_to_global",
                    skill=invalid_name,
                    source=primary_global_inventory.root.path / invalid_name,
                    dest=invalid_dest,
                    reason="Repair invalid secondary global skill entry with preferred global link",
                )
                continue

            if canonical_inventory and invalid_name in canonical_inventory.skills:
                add_action(
                    action="sync_copy",
                    skill=invalid_name,
                    source=canonical_inventory.skills[invalid_name].path,
                    dest=invalid_dest,
                    reason="Repair invalid global skill entry from canonical copy",
                )

    for skill in sorted(all_skill_names):
        if skill in DEPRECATED_SKILL_REPLACEMENTS:
            continue
        eligible = eligible_inventories(skill)
        exclusive_kind = _exclusive_global_kind(skill)
        entries = [(inv.root, inv.skills[skill]) for inv in eligible if skill in inv.skills]
        canonical_has_skill = bool(canonical_inventory and skill in canonical_inventory.skills)
        deprecated_aliases = {
            deprecated
            for deprecated, replacement in DEPRECATED_SKILL_REPLACEMENTS.items()
            if replacement == skill
        }
        primary_global_root = primary_global_inventory.root if primary_global_inventory else None
        primary_global_entry = (
            primary_global_inventory.skills.get(skill) if primary_global_inventory else None
        )
        primary_global_target = primary_global_root.path / skill if primary_global_root else None
        promoted_sec_root = promoted_secondary_roots.get(skill)

        if canonical_has_skill:
            canonical_entry = canonical_inventory.skills[skill]
            for root, entry in entries:
                if root.kind == "canonical":
                    continue
                # WHY: promote_to_primary writes the primary copy and relinks the promoted
                # secondary root at priority -1, so follow-up sync/link actions would
                # duplicate the write or overwrite that symlink back into a concrete dir.
                if (
                    promoted_sec_root is not None
                    and primary_global_root is not None
                    and root.path in {primary_global_root.path, promoted_sec_root}
                ):
                    continue
                # --only-existing: skip skills not already in this root
                if only_existing and skill not in {
                    e.name for inv in inventories if inv.root.path == root.path for e in inv.skills.values()
                }:
                    continue

                if (
                    root.kind == "local"
                    and local_policy == "prefer-global-link"
                    and skill not in keep_local_skills
                    and preferred_global_for_skill(skill, inventories)
                ):
                    continue

                prefer_link_secondary_globals = (
                    global_policy == "prefer-primary-link"
                    or (
                        codex_agents_dedupe
                        and root.kind == "global-codex"
                        and primary_global_root is not None
                        and primary_global_root.kind == "global-agents"
                    )
                )
                if (
                    exclusive_kind is None
                    and root.kind.startswith("global-")
                    and prefer_link_secondary_globals
                    and primary_global_root
                    and root.kind != primary_global_root.kind
                ):
                    if primary_global_entry or enforce_mirror or promoted_sec_root is not None:
                        if _shares_resolved_target(entry, primary_global_target):
                            continue

                        code = "GLOBAL_DUPLICATE_PRIMARY"
                        message = "Secondary global should symlink to preferred global source"
                        severity = "warning"
                        if entry.dir_hash == canonical_entry.dir_hash:
                            code = "GLOBAL_DUPLICATE_PRIMARY_IDENTICAL"
                            message = "Secondary global matches canonical; symlink to preferred global recommended"
                            severity = "info"

                        add_issue(
                            severity=severity,
                            code=code,
                            skill=skill,
                            root=root.path,
                            global_root=primary_global_target,
                            message=message,
                        )
                        add_action(
                            action="relink_to_global",
                            skill=skill,
                            source=primary_global_target,
                            dest=root.path / skill,
                            reason="Prefer linking secondary globals to primary global root",
                        )
                        continue

                needs_concrete_copy = root.kind == exclusive_kind and entry.is_symlink
                if entry.dir_hash != canonical_entry.dir_hash or needs_concrete_copy:
                    add_issue(
                        severity="warning",
                        code="CONCRETE_GLOBAL_REQUIRED" if needs_concrete_copy else "CONTENT_DRIFT",
                        skill=skill,
                        root=root.path,
                        canonical=canonical_entry.path,
                        message=(
                            "Exclusive global skill must be a concrete copy"
                            if needs_concrete_copy else "Skill content differs from canonical copy"
                        ),
                    )
                    add_action(
                        action="sync_copy",
                        skill=skill,
                        source=canonical_entry.path,
                        dest=root.path / skill,
                        reason="Align with canonical copy",
                    )

            if enforce_mirror and not only_existing:
                for inv in eligible:
                    if not inv.root.kind.startswith("global-"):
                        continue
                    if (
                        promoted_sec_root is not None
                        and primary_global_root is not None
                        and inv.root.path == primary_global_root.path
                    ):
                        continue
                    # WHY: absent secondary global roots mean that harness is not
                    # configured on this machine; mirroring would create unused dirs.
                    if not inv.root.exists and (
                        primary_global_root is None or inv.root.kind != primary_global_root.kind
                    ):
                        continue
                    if skill in inv.skills:
                        continue
                    if skill in invalid_by_root.get(inv.root.path, set()):
                        continue
                    if deprecated_aliases.intersection(inv.skills.keys()):
                        continue
                    prefer_link_missing_secondary = (
                        global_policy == "prefer-primary-link"
                        or (
                            codex_agents_dedupe
                            and inv.root.kind == "global-codex"
                            and primary_global_root is not None
                            and primary_global_root.kind == "global-agents"
                        )
                    )
                    if (
                        exclusive_kind is None
                        and prefer_link_missing_secondary
                        and primary_global_root
                        and inv.root.kind != primary_global_root.kind
                    ):
                        add_issue(
                            severity="info",
                            code="MISSING_GLOBAL_LINK",
                            skill=skill,
                            root=inv.root.path,
                            global_root=primary_global_target,
                            message="Secondary global missing link to preferred global source",
                        )
                        add_action(
                            action="relink_to_global",
                            skill=skill,
                            source=primary_global_target,
                            dest=inv.root.path / skill,
                            reason="Create missing secondary global link to preferred root",
                        )
                        continue
                    add_issue(
                        severity="info",
                        code="MISSING_GLOBAL_MIRROR",
                        skill=skill,
                        root=inv.root.path,
                        canonical=canonical_entry.path,
                        message="Canonical skill missing in global mirror",
                    )
                    add_action(
                        action="create_copy",
                        skill=skill,
                        source=canonical_entry.path,
                        dest=inv.root.path / skill,
                        reason="Create missing global mirror from canonical",
                    )

        if exclusive_kind is not None and not canonical_has_skill:
            for root, entry in entries:
                if root.kind == exclusive_kind and entry.is_symlink:
                    add_issue(
                        severity="warning",
                        code="CONCRETE_GLOBAL_REQUIRED",
                        skill=skill,
                        root=root.path,
                        message="Exclusive global link needs a canonical source to install a concrete copy",
                    )

        # Detect cross-global drift even when canonical is absent.
        global_entries = [
            (root, entry)
            for root, entry in entries
            if root.kind.startswith("global-")
        ]
        if (
            exclusive_kind is None
            and not canonical_has_skill
            and codex_agents_dedupe
            and agents_global_inventory is not None
            and codex_global_inventory is not None
        ):
            agents_entry = next(
                (entry for root, entry in global_entries if root.kind == "global-agents"),
                None,
            )
            codex_entry = next(
                (entry for root, entry in global_entries if root.kind == "global-codex"),
                None,
            )

            if agents_entry and codex_entry:
                if not _shares_resolved_target(codex_entry, agents_entry.path):
                    code = "CODEX_AGENTS_DUPLICATE"
                    message = (
                        "Codex and Agents roots are aggregated by Codex; "
                        "Codex copy should symlink to Agents source to avoid duplicate catalog entries"
                    )
                    severity = "warning"
                    if codex_entry.dir_hash == agents_entry.dir_hash:
                        code = "CODEX_AGENTS_DUPLICATE_IDENTICAL"
                        message = (
                            "Codex copy matches Agents source; symlink recommended "
                            "to avoid duplicate catalog entries"
                        )
                        severity = "info"

                    add_issue(
                        severity=severity,
                        code=code,
                        skill=skill,
                        root=codex_global_inventory.root.path,
                        global_root=agents_entry.path,
                        message=message,
                    )
                    add_action(
                        action="relink_to_global",
                        skill=skill,
                        source=agents_entry.path,
                        dest=codex_global_inventory.root.path / skill,
                        reason="Codex dedupe: prefer Agents source for aggregated catalogs",
                    )
            elif (
                (agents_entry or promoted_sec_root is not None)
                and not codex_entry
                and enforce_mirror
                and codex_global_inventory.root.exists
            ):
                agents_target = agents_global_inventory.root.path / skill
                add_issue(
                    severity="info",
                    code="MISSING_CODEX_LINK_TO_AGENTS",
                    skill=skill,
                    root=codex_global_inventory.root.path,
                    global_root=agents_target,
                    message="Codex global missing link to Agents source",
                )
                add_action(
                    action="relink_to_global",
                    skill=skill,
                    source=agents_target,
                    dest=codex_global_inventory.root.path / skill,
                    reason="Create missing Codex link to Agents source",
                )
        if len(global_entries) > 1 and not (
            global_policy == "prefer-primary-link" and canonical_has_skill
        ):
            preferred = preferred_global_for_skill(skill, inventories)
            if preferred:
                _, preferred_entry = preferred
                target_global_path = (
                    primary_global_target
                    if promoted_sec_root is not None and primary_global_target is not None
                    else preferred_entry.path
                )
                preferred_target = target_global_path.resolve()
                for root, entry in global_entries:
                    if entry.path == target_global_path or (
                        promoted_sec_root is not None
                        and primary_global_root is not None
                        and root.path in {primary_global_root.path, promoted_sec_root}
                    ):
                        continue
                    if global_policy == "prefer-primary-link":
                        if _shares_resolved_target(entry, preferred_target):
                            continue

                        code = "GLOBAL_DUPLICATE_PREFERRED"
                        message = "Secondary global should symlink to preferred global source"
                        severity = "warning"
                        if entry.dir_hash == preferred_entry.dir_hash:
                            code = "GLOBAL_DUPLICATE_PREFERRED_IDENTICAL"
                            message = "Secondary global matches preferred source; symlink recommended"
                            severity = "info"

                        add_issue(
                            severity=severity,
                            code=code,
                            skill=skill,
                            root=root.path,
                            global_root=target_global_path,
                            message=message,
                        )
                        add_action(
                            action="relink_to_global",
                            skill=skill,
                            source=target_global_path,
                            dest=root.path / skill,
                            reason="Prefer linking global duplicates to preferred source",
                        )
                        continue
                    if entry.dir_hash == preferred_entry.dir_hash:
                        continue
                    add_issue(
                        severity="warning",
                        code="GLOBAL_DRIFT",
                        skill=skill,
                        root=root.path,
                        global_root=target_global_path,
                        message="Global copies differ from preferred global source",
                    )
                    if not (canonical_inventory and skill in canonical_inventory.skills):
                        add_action(
                            action="sync_copy",
                            skill=skill,
                            source=target_global_path,
                            dest=root.path / skill,
                            reason="Align global copy with preferred global source",
                        )

        if local_policy == "prefer-global-link":
            preferred = preferred_global_for_skill(skill, inventories)
            if preferred is None:
                continue
            _, global_entry = preferred
            local_link_source = (
                primary_global_target
                if promoted_sec_root is not None and primary_global_target is not None
                else global_entry.path
            )
            global_target = local_link_source.resolve()

            for root, entry in entries:
                if root.kind != "local":
                    continue
                if skill in keep_local_skills:
                    continue

                # A local entry is correctly wired if it links to the global copy
                # *or* straight to canonical. Global roots hold copies produced
                # by the sync, so only the first was ever recognised — but a
                # project repository links to canonical on purpose. Project scope
                # exists for skills that are deliberately *not* global (four
                # design skills were cut from the machine-global root in dojo
                # PR #61 so they are paid for only where they are used), and
                # routing those through a global copy that does not exist is not
                # possible. Requiring it would report correct wiring as a
                # duplicate on every run, in the one place the convention is
                # already right.
                canonical_target = (
                    (canonical_inventory.root.path / skill).resolve()
                    if canonical_inventory and skill in canonical_inventory.skills
                    else None)
                if any(_shares_resolved_target(entry, t) for t in (global_target, canonical_target)):
                    continue

                code = "LOCAL_DUPLICATE_GLOBAL"
                message = "Local copy duplicates a global skill and should link to global"
                severity = "warning"
                if entry.dir_hash == global_entry.dir_hash:
                    code = "LOCAL_DUPLICATE_GLOBAL_IDENTICAL"
                    message = "Local copy matches global; symlink recommended"
                    severity = "info"

                add_issue(
                    severity=severity,
                    code=code,
                    skill=skill,
                    local_root=root.path,
                    global_root=local_link_source,
                    message=message,
                )
                add_action(
                    action="relink_to_global",
                    skill=skill,
                    source=local_link_source,
                    dest=root.path / skill,
                    reason="Prefer global link for local duplicate",
                )

    for deprecated_skill, replacement_skill in sorted(DEPRECATED_SKILL_REPLACEMENTS.items()):
        eligible = eligible_inventories(replacement_skill)
        replacement_exists_somewhere = (
            (canonical_inventory and replacement_skill in canonical_inventory.skills)
            or preferred_global_for_skill(replacement_skill, eligible) is not None
        )
        if not replacement_exists_somewhere:
            continue

        for inv in eligible:
            deprecated_entry = inv.skills.get(deprecated_skill)
            if not deprecated_entry:
                continue

            replacement_entry = inv.skills.get(replacement_skill)
            replacement_dest = inv.root.path / replacement_skill
            deprecated_dest = inv.root.path / deprecated_skill

            add_issue(
                severity="warning" if replacement_entry is None else "info",
                code="DEPRECATED_SKILL_NAME",
                skill=deprecated_skill,
                root=inv.root.path,
                canonical=canonical_inventory.skills[replacement_skill].path
                if canonical_inventory and replacement_skill in canonical_inventory.skills
                else None,
                message=(
                    f"Deprecated skill name should be replaced with canonical "
                    f"'{replacement_skill}'"
                ),
            )

            if replacement_entry is not None:
                add_action(
                    action="remove_deprecated_skill",
                    skill=deprecated_skill,
                    source=replacement_entry.path,
                    dest=replacement_dest,
                    deprecated_dest=deprecated_dest,
                    reason="Remove deprecated alias after canonical replacement is present",
                )
                continue

            replacement_source = _replacement_source_for_root(
                replacement_skill=replacement_skill,
                root=inv.root,
                inventories=eligible,
                canonical_inventory=canonical_inventory,
                primary_global_inventory=(
                    None if _exclusive_global_kind(replacement_skill) else primary_global_inventory
                ),
                local_policy=local_policy,
                global_policy=global_policy,
                codex_agents_dedupe=codex_agents_dedupe,
                enforce_mirror=enforce_mirror,
            )
            if replacement_source is None:
                continue

            source, use_symlink, reason = replacement_source
            add_action(
                action="replace_deprecated_skill",
                skill=deprecated_skill,
                source=source,
                dest=replacement_dest,
                deprecated_dest=deprecated_dest,
                link=use_symlink,
                reason=reason,
            )

    deduped_actions: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str]] = set()
    for action in actions:
        if action["action"] == "remove_deprecated_skill":
            key = ("remove_deprecated_skill", str(action["deprecated_dest"]))
        else:
            key = ("write", str(action["dest"]))
        if key in seen_keys:
            if action["action"] != "replace_deprecated_skill":
                continue
            # One replacement write may serve several deprecated names. Keep
            # each source's cleanup even when its destination write is shared.
            action = {**action, "action": "remove_deprecated_skill"}
            key = ("remove_deprecated_skill", str(action["deprecated_dest"]))
            if key in seen_keys:
                continue
        seen_keys.add(key)
        deduped_actions.append(action)

    # Informational: each copy's version against its source (canonical, else the
    # preferred global). Planning above never reads versions.
    versions: list[dict[str, Any]] = []
    for skill in sorted(all_skill_names):
        if skill in DEPRECATED_SKILL_REPLACEMENTS or not skill_in_scope(skill):
            continue
        if canonical_inventory and skill in canonical_inventory.skills:
            source_root, source_entry = canonical_inventory.root, canonical_inventory.skills[skill]
        elif (preferred := preferred_global_for_skill(skill, inventories)) is not None:
            source_root, source_entry = preferred
        else:
            continue
        for inv in inventories:
            entry = inv.skills.get(skill)
            if entry is None or inv.root.path == source_root.path:
                continue
            delta, note = version_delta(
                source_entry.version, entry.version, entry.dir_hash == source_entry.dir_hash,
            )
            versions.append({
                "skill": skill,
                "root": str(inv.root.path),
                "root_kind": inv.root.kind,
                "is_symlink": entry.is_symlink,
                "source_root": str(source_root.path),
                "source_version": source_entry.version,
                "current_version": entry.version,
                "version_delta": delta,
                "version_note": note,
                "content_drift": entry.dir_hash != source_entry.dir_hash,
            })

    report = {
        "generated_at": utc_now_iso(),
        "cwd": str(Path.cwd()),
        "canonical_root": str(context.canonical_root) if context.canonical_root else None,
        "roots": [
            {
                "path": str(inv.root.path),
                "kind": inv.root.kind,
                "label": inv.root.label,
                "exists": inv.root.exists,
                "skill_count": len(inv.skills),
                "invalid_entries": [
                    name for name in inv.invalid_entries if skill_in_scope(name)
                ],
            }
            for inv in inventories
        ],
        "local_policy": local_policy,
        "global_policy": global_policy,
        "codex_agents_dedupe": codex_agents_dedupe,
        "keep_local_skills": sorted(keep_local_skills),
        "selected_skills": sorted(selected_skills),
        "enforce_mirror": enforce_mirror,
        "issues": [_to_jsonable_issue(issue) for issue in issues],
        "actions": [_to_jsonable_issue(action) for action in deduped_actions],
        "versions": versions,
    }
    return report


def summarize_report(report: dict[str, Any]) -> str:
    lines: list[str] = []
    canonical = report.get("canonical_root")
    lines.append(f"Canonical root: {canonical or 'none'}")
    selected = report.get("selected_skills") or []
    if selected:
        lines.append(f"Selected skills: {', '.join(selected)}")
    lines.append("Roots:")
    for root in report["roots"]:
        suffix = " (missing)" if not root["exists"] else ""
        lines.append(
            f"- {root['kind']}: {root['path']} | skills={root['skill_count']}{suffix}"
        )

    issue_count = len(report["issues"])
    action_count = len(report["actions"])
    lines.append(f"Issues: {issue_count}")
    lines.append(f"Planned actions: {action_count}")

    if issue_count:
        lines.append("Issue summary:")
        for issue in report["issues"][:20]:
            skill = issue.get("skill", "<unknown>")
            code = issue.get("code", "ISSUE")
            msg = issue.get("message", "")
            lines.append(f"- [{code}] {skill}: {msg}")
        if issue_count > 20:
            lines.append(f"- ... ({issue_count - 20} more)")

    deltas = [row for row in report.get("versions", []) if row["version_delta"] != "equal"]
    if deltas:
        lines.append("Version deltas:")
        for row in deltas[:20]:
            current = row["current_version"] or "missing"
            source = row["source_version"] or "missing"
            note = f"; {row['version_note']}" if row["version_note"] else ""
            lines.append(
                f"- {row['skill']} @ {row['root_kind']}: {row['version_delta']} "
                f"(current {current}, source {source}{note})"
            )
        if len(deltas) > 20:
            lines.append(f"- ... ({len(deltas) - 20} more)")

    return "\n".join(lines)


def write_json(path: str | Path, payload: dict[str, Any]) -> None:
    output = _expand(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _backup_destination(dest: Path, backup_root: Path, stamp: str) -> Path | None:
    if not dest.exists() and not dest.is_symlink():
        return None

    digest = hashlib.sha1(str(dest).encode("utf-8")).hexdigest()[:10]
    backup_dir = backup_root / stamp
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"{dest.name}-{digest}"

    if backup_path.exists() or backup_path.is_symlink():
        counter = 1
        while True:
            candidate = backup_dir / f"{dest.name}-{digest}-{counter}"
            if not candidate.exists() and not candidate.is_symlink():
                backup_path = candidate
                break
            counter += 1

    shutil.move(str(dest), str(backup_path))
    return backup_path


def _replace_with_copy(source: Path, dest: Path) -> None:
    src = source.resolve()
    if not src.exists() or not src.is_dir():
        raise FileNotFoundError(f"Copy source does not exist or is not a directory: {source}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dest, symlinks=True, ignore=_copy_ignore)


def _copy_ignore(_directory: str, names: list[str]) -> set[str]:
    return {
        name
        for name in names
        if name in IGNORE_NAMES or Path(name).suffix in IGNORE_FILE_SUFFIXES
    }


def _replace_with_symlink(source: Path, dest: Path) -> None:
    if not source.exists():
        raise FileNotFoundError(f"Symlink source does not exist: {source}")
    target = source.resolve()
    if not target.exists():
        raise FileNotFoundError(f"Resolved symlink source does not exist: {target}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.symlink_to(target, target_is_directory=True)


def _action_priority(action: dict[str, Any]) -> tuple[int, str]:
    action_type = action["action"]
    if action_type == "promote_to_primary":
        return (-1, str(action["dest"]))  # must run before any relinking
    if action_type in {"sync_copy", "create_copy"}:
        return (0, str(action["dest"]))
    if action_type == "replace_deprecated_skill" and not action.get("link"):
        return (1, str(action["dest"]))
    if action_type == "remove_deprecated_skill":
        return (5, str(action["deprecated_dest"]))  # after replacement copies/links
    if action_type == "relink_to_global":
        return (3, str(action["dest"]))
    if action_type == "replace_deprecated_skill" and action.get("link"):
        return (4, str(action["dest"]))
    return (5, str(action.get("dest", action.get("deprecated_dest", ""))))


def apply_actions(
    report: dict[str, Any],
    apply: bool,
    backup_root: str,
) -> dict[str, Any]:
    actions = report.get("actions", [])
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_base = _expand(backup_root)

    result = {
        "mode": "apply" if apply else "dry-run",
        "planned": actions,
        "applied": [],
        "backups": [],
        "errors": [],
        "backup_root": str(backup_base),
        "discarded_backups": [],
        "record_path": None,
        "installations": [],
    }

    if not apply:
        return result

    recovery = backup_policy.GitRecovery(report.get("canonical_root"))
    ordered_actions = sorted(actions, key=_action_priority)

    for action in ordered_actions:
        action_type = action["action"]
        source = _expand(action["source"]) if action.get("source") else None
        dest = _expand_nofollow(action["dest"])

        try:
            if (
                action_type in {"sync_copy", "create_copy", "relink_to_global",
                                "replace_deprecated_skill", "promote_to_primary"}
                and action.get("source")
                and _source_depends_on_dest(_expand_nofollow(action["source"]), dest)
            ):
                raise RuntimeError(
                    f"Refusing self-referential {action_type}: source {action['source']} resolves through destination {dest}"
                )

            if action_type in {"sync_copy", "create_copy", "relink_to_global",
                               "replace_deprecated_skill", "remove_stale_entry",
                               "promote_to_primary"}:
                backup = _backup_destination(dest, backup_base, stamp)
                if backup:
                    result["backups"].append({"dest": str(dest), "backup": str(backup)})

            expected = None
            source_proof = None
            if source is not None:
                expected = backup_policy.snapshot(source, ignore=_copy_ignore)
                source_proof = recovery.prove(source, source.name)

            if action_type == "promote_to_primary":
                # Copy concrete skill to primary global, then relink secondary
                _replace_with_copy(source, dest)
                secondary_dest = _expand_nofollow(action["secondary_dest"])
                sec_backup = _backup_destination(secondary_dest, backup_base, stamp)
                if sec_backup:
                    result["backups"].append({"dest": str(secondary_dest), "backup": str(sec_backup)})
                _replace_with_symlink(dest, secondary_dest)
            elif action_type in {"sync_copy", "create_copy"}:
                _replace_with_copy(source, dest)
            elif action_type == "relink_to_global":
                _replace_with_symlink(source, dest)
            elif action_type == "remove_stale_entry":
                # The backup above already moved it aside; removal *is* the action,
                # and routing it through the same backup path means nothing is
                # deleted outright.
                pass
            elif action_type == "remove_deprecated_skill":
                backup = _backup_destination(_expand_nofollow(action["deprecated_dest"]), backup_base, stamp)
                if backup:
                    result["backups"].append(
                        {
                            "dest": str(_expand_nofollow(action["deprecated_dest"])),
                            "backup": str(backup),
                        }
                    )
            elif action_type == "replace_deprecated_skill":
                deprecated_dest = _expand_nofollow(action["deprecated_dest"])
                deprecated_backup = _backup_destination(deprecated_dest, backup_base, stamp)
                if deprecated_backup:
                    result["backups"].append(
                        {"dest": str(deprecated_dest), "backup": str(deprecated_backup)}
                    )
                if action.get("link"):
                    _replace_with_symlink(source, dest)
                else:
                    _replace_with_copy(source, dest)
            else:
                raise ValueError(f"Unsupported action type: {action_type}")

            # Verify actual replacement before releasing any rollback storage.
            if action_type in {"remove_stale_entry", "remove_deprecated_skill"}:
                removed = _expand_nofollow(action.get("deprecated_dest", action["dest"]))
                if removed.exists() or removed.is_symlink():
                    raise RuntimeError(f"Removal verification failed: {removed}")
            elif action_type == "relink_to_global" or (action_type == "replace_deprecated_skill" and action.get("link")):
                if not dest.is_symlink() or dest.resolve() != source.resolve():
                    raise RuntimeError(f"Link verification failed: {dest}")
            else:
                if dest.is_symlink() or backup_policy.snapshot(dest) != expected:
                    raise RuntimeError(f"Copy verification failed: {dest}")
                if action_type == "promote_to_primary" and (
                    not secondary_dest.is_symlink() or secondary_dest.resolve() != dest.resolve()
                ):
                    raise RuntimeError(f"Promotion link verification failed: {secondary_dest}")
            result["installations"].append({
                "action": action_type, "dest": str(dest),
                "source": str(source) if source else None,
                "source_recovery": source_proof,
                "source_fingerprint": backup_policy.fingerprint(expected) if expected is not None else None,
            })
            result["applied"].append(action)
        except Exception as exc:  # noqa: BLE001
            result["errors"].append(
                {
                    "action": action,
                    "error": str(exc),
                }
            )

    # Persist restoration coordinates before deleting recoverable rollback data.
    # Unique/unknown state is never aged out, and any failure keeps this run intact.
    records = []
    for backup in result["backups"]:
        proof = recovery.prove(Path(backup["backup"]), Path(backup["dest"]).name)
        backup["recovery"] = proof
        backup["reason"] = (
            "Preserved because this apply failed" if result["errors"] else
            "Recoverable from recorded Git tree or link target" if proof else
            "No exact committed tree match; preserve unique or uncertain contents"
        )
        records.append(dict(backup))
    if actions:
        try:
            result["record_path"] = str(backup_policy.save_record(backup_base, {
                "canonical_root": report.get("canonical_root"),
                "installations": result["installations"], "backups": records,
                "apply_errors": result["errors"],
            }))
            if not result["errors"]:
                for backup in list(result["backups"]):
                    proof = backup["recovery"]
                    path = Path(backup["backup"])
                    if proof and backup_policy.still_matches(path, proof):
                        backup_policy.discard(path)
                        result["discarded_backups"].append(backup)
                        result["backups"].remove(backup)
        except Exception as exc:
            result["errors"].append({"action": {"action": "recovery-record", "skill": ""}, "error": str(exc)})

    return result


def print_json(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, indent=2))


def root_describe(context: Context, ignore_dirs: set[str] | None = None) -> dict[str, Any]:
    inventories = [scan_root(root, ignore_dirs) for root in context.roots]
    return {
        "generated_at": utc_now_iso(),
        "cwd": str(Path.cwd()),
        "canonical_root": str(context.canonical_root) if context.canonical_root else None,
        "roots": [
            {
                **asdict(inv.root),
                "path": str(inv.root.path),
                "skills": sorted(inv.skills.keys()),
                "skill_count": len(inv.skills),
                "invalid_entries": inv.invalid_entries,
            }
            for inv in inventories
        ],
    }
