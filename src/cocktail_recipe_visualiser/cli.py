from __future__ import annotations

import argparse
from pathlib import Path

from .api import make_poster_from_file
from .styles import SUPPORTED_STYLES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an SVG cocktail recipe poster.")
    parser.add_argument("--recipe", required=True, help="Path to a cocktail recipe JSON file.")
    parser.add_argument("--style", choices=sorted(SUPPORTED_STYLES), default="minimal")
    parser.add_argument("--out", required=True, help="Output SVG path.")
    parser.add_argument("--cocktail", help="Optional display name override.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    svg = make_poster_from_file(args.recipe, style=args.style, title_override=args.cocktail)
    Path(args.out).write_text(svg, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
