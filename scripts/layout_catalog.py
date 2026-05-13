#!/usr/bin/env python3
"""Inspect and validate the bundled WeChat article layout catalog."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
LAYOUT_ROOT = ROOT / "article_layout"
INDEX_PATH = LAYOUT_ROOT / "style_index.json"


class CatalogError(RuntimeError):
    """Raised when the layout catalog is invalid."""


def read_index() -> dict:
    if not INDEX_PATH.exists():
        raise CatalogError(f"Missing style index: {INDEX_PATH.relative_to(ROOT)}")
    try:
        return json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CatalogError(f"Invalid JSON in {INDEX_PATH.relative_to(ROOT)}: {exc}") from exc


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def iter_styles(index: dict) -> list[dict]:
    styles = index.get("styles")
    if not isinstance(styles, list) or not styles:
        raise CatalogError("style_index.json must contain a non-empty styles list.")
    return styles


def validate_catalog() -> dict:
    index = read_index()
    errors: list[str] = []

    common_file = index.get("common_rules_file")
    if not isinstance(common_file, str) or not common_file:
        errors.append("common_rules_file must be a non-empty string.")
    elif not (LAYOUT_ROOT / common_file).exists():
        errors.append(f"Missing common rules file: article_layout/{common_file}")

    names: set[str] = set()
    for i, style in enumerate(iter_styles(index), start=1):
        name = style.get("name")
        file_name = style.get("file")
        image_name = style.get("image")
        use_cases = style.get("use_cases")

        if not isinstance(name, str) or not name:
            errors.append(f"Style #{i} missing name.")
        elif name in names:
            errors.append(f"Duplicate style name: {name}")
        else:
            names.add(name)

        if not isinstance(file_name, str) or not file_name:
            errors.append(f"Style {name or i} missing file.")
        elif not (LAYOUT_ROOT / file_name).exists():
            errors.append(f"Style {name or i} missing file: article_layout/{file_name}")

        if not isinstance(image_name, str) or not image_name:
            errors.append(f"Style {name or i} missing image.")
        elif not (LAYOUT_ROOT / image_name).exists():
            errors.append(f"Style {name or i} missing image: article_layout/{image_name}")

        if not isinstance(use_cases, list) or not all(isinstance(item, str) and item for item in use_cases):
            errors.append(f"Style {name or i} use_cases must be a non-empty string list.")

    if errors:
        raise CatalogError("; ".join(errors))

    return {
        "ok": True,
        "package_name": index.get("package_name"),
        "version": index.get("version"),
        "common_rules_file": f"article_layout/{common_file}",
        "style_count": len(index["styles"]),
        "styles": [style["name"] for style in index["styles"]],
    }


def find_style(index: dict, name: str | None, use_case: str | None) -> dict:
    styles = iter_styles(index)
    if name:
        for style in styles:
            if style.get("name") == name:
                return style
        raise CatalogError(f"Unknown style name: {name}")

    if use_case:
        for style in styles:
            if use_case in style.get("use_cases", []):
                return style
        raise CatalogError(f"No style matched use case: {use_case}")

    raise CatalogError("Provide --name or --use-case.")


def command_validate(_: argparse.Namespace) -> int:
    print(json.dumps(validate_catalog(), ensure_ascii=False, indent=2))
    return 0


def command_list_styles(_: argparse.Namespace) -> int:
    index = read_index()
    payload = [
        {
            "name": style["name"],
            "file": f"article_layout/{style['file']}",
            "image": f"article_layout/{style['image']}",
            "use_cases": style["use_cases"],
        }
        for style in iter_styles(index)
    ]
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def command_show_style(args: argparse.Namespace) -> int:
    index = read_index()
    style = find_style(index, args.name, args.use_case)
    style_path = LAYOUT_ROOT / style["file"]
    payload = {
        "name": style["name"],
        "file": rel(style_path),
        "image": rel(LAYOUT_ROOT / style["image"]),
        "use_cases": style["use_cases"],
    }
    if args.include_body:
        payload["body"] = style_path.read_text(encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="WeChat article layout catalog helper")
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="Validate catalog files and references")
    validate.set_defaults(func=command_validate)

    list_styles = sub.add_parser("list-styles", help="List available article layout styles")
    list_styles.set_defaults(func=command_list_styles)

    show = sub.add_parser("show-style", help="Show one style by name or use case")
    show.add_argument("--name", help="Exact style name, for example 极简知识科普风")
    show.add_argument("--use-case", help="Exact use case, for example 科普")
    show.add_argument("--include-body", action="store_true", help="Include the Markdown style guide body")
    show.set_defaults(func=command_show_style)

    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (CatalogError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
