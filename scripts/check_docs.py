#!/usr/bin/env python3
"""Validate farmctl developer documentation links and integration coverage."""

from __future__ import annotations

import ast
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_FILES = (ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md")))
INLINE_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", re.MULTILINE)
CATALOG = ROOT / "docs" / "integration-role-catalog.md"
REQUIRED_CATALOG_LINKS = {
    ROOT / "README.md": CATALOG,
    ROOT / "docs" / "cli-reference.md": CATALOG,
}


def heading_slug(heading: str) -> str:
    """Return GitHub's usual fragment form for a Markdown heading."""
    heading = re.sub(r"`([^`]*)`", r"\1", heading)
    heading = re.sub(r"<[^>]+>", "", heading).strip().lower()
    heading = re.sub(r"[^\w\- ]", "", heading)
    return re.sub(r"\s+", "-", heading)


def markdown_headings(path: Path) -> set[str]:
    """Read heading anchors, including GitHub-style suffixes for duplicates."""
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    for match in HEADING.finditer(path.read_text(encoding="utf-8")):
        slug = heading_slug(match.group(1))
        count = counts.get(slug, 0)
        slugs.add(slug if count == 0 else f"{slug}-{count}")
        counts[slug] = count + 1
    return slugs


def validate_markdown_links() -> list[str]:
    errors: list[str] = []
    catalog_links_found: set[Path] = set()
    for source in MARKDOWN_FILES:
        if not source.is_file():
            errors.append(f"Missing documentation file: {source.relative_to(ROOT)}")
            continue
        content = source.read_text(encoding="utf-8")
        for match in INLINE_LINK.finditer(content):
            target_text = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
            parsed = urlsplit(target_text)
            if parsed.scheme or parsed.netloc:
                continue
            target = (
                (source.parent / unquote(parsed.path)).resolve()
                if parsed.path else source.resolve()
            )
            if not target.is_file():
                errors.append(
                    f"{source.relative_to(ROOT)}: missing local link target {target_text!r}"
                )
                continue
            if target == CATALOG.resolve():
                catalog_links_found.add(source.resolve())
            if parsed.fragment and target.suffix.lower() in {".md", ".markdown"}:
                if unquote(parsed.fragment) not in markdown_headings(target):
                    errors.append(
                        f"{source.relative_to(ROOT)}: missing heading #{parsed.fragment} "
                        f"in {target.relative_to(ROOT)}"
                    )

    for source, target in REQUIRED_CATALOG_LINKS.items():
        if source.resolve() not in catalog_links_found:
            errors.append(
                f"{source.relative_to(ROOT)} must link to {target.relative_to(ROOT)}"
            )
    return errors


def read_python_constant(path: Path, name: str):
    """Read a literal module-level assignment without importing the module."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == name
            for target in node.targets
        ):
            return ast.literal_eval(node.value)
        if (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == name
        ):
            return ast.literal_eval(node.value)
    raise ValueError(f"No literal assignment for {name} found in {path}")


def validate_integration_catalog() -> tuple[list[str], int]:
    errors: list[str] = []
    try:
        components = read_python_constant(
            ROOT / "src" / "farmctl" / "integration_inventory.py", "COMPONENTS"
        )
        integration_groups = read_python_constant(
            ROOT / "src" / "farmctl" / "integration_menu.py", "INTEGRATION_GROUPS"
        )
    except (SyntaxError, TypeError, ValueError) as exc:
        return [f"Could not read component/group constants: {exc}"], 0

    grouped = [name for _category, names in integration_groups for name in names]
    group_counts = Counter(grouped)
    duplicates = sorted(name for name, count in group_counts.items() if count > 1)
    missing = sorted(set(components) - set(grouped))
    unknown = sorted(set(grouped) - set(components))
    if duplicates:
        errors.append(f"Components assigned to multiple primary roles: {', '.join(duplicates)}")
    if missing:
        errors.append(f"Components missing from role groups: {', '.join(missing)}")
    if unknown:
        errors.append(f"Unknown components in role groups: {', '.join(unknown)}")

    if not CATALOG.is_file():
        errors.append("Missing docs/integration-role-catalog.md")
    else:
        catalog_text = CATALOG.read_text(encoding="utf-8")
        category_section = catalog_text.split("## Selector implementation and maintenance", 1)[0]
        documented = re.findall(r"\(`([a-z][a-z0-9-]*)`\)", category_section)
        doc_counts = Counter(documented)
        documented_duplicates = sorted(name for name, count in doc_counts.items() if count > 1)
        documented_missing = sorted(set(components) - set(documented))
        documented_unknown = sorted(set(documented) - set(components))
        if documented_duplicates:
            errors.append(
                "Components documented more than once: " + ", ".join(documented_duplicates)
            )
        if documented_missing:
            errors.append(
                "Components missing from developer catalog: " + ", ".join(documented_missing)
            )
        if documented_unknown:
            errors.append(
                "Unknown components in developer catalog: " + ", ".join(documented_unknown)
            )

    return errors, len(components)


def main() -> int:
    errors = validate_markdown_links()
    catalog_errors, component_count = validate_integration_catalog()
    errors.extend(catalog_errors)
    if errors:
        print("Documentation/catalog checks failed:", file=sys.stderr)
        for error in errors:
            print(f" - {error}", file=sys.stderr)
        return 1
    print(
        "Documentation links and integration catalog checks passed "
        f"({component_count} components)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
