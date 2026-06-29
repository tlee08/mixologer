from __future__ import annotations

import argparse
from pathlib import Path

from .api import make_poster_from_file
from .models import CocktailRecipe
from .planner import plan_poster_fallback
from .styles import SUPPORTED_STYLES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an SVG cocktail recipe poster.")
    parser.add_argument("--recipe", required=True, help="Path to a cocktail recipe JSON file.")
    parser.add_argument("--style", choices=sorted(SUPPORTED_STYLES), default="minimal")
    parser.add_argument("--out", required=True, help="Output SVG path.")
    parser.add_argument("--cocktail", help="Optional display name override.")
    parser.add_argument(
        "--use-llm", action="store_true",
        help="Use PydanticAI (DeepSeek) for creative layout planning. Falls back to deterministic planner on failure.",
    )
    parser.add_argument(
        "--emphasis", choices=["title-heavy", "visual", "balanced", "minimalist"],
        default=None, help="Layout emphasis preset (deterministic mode only).",
    )
    parser.add_argument(
        "--layout", choices=["side-by-side", "stacked"],
        default=None, help="Recipe section layout (deterministic mode only).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.emphasis or args.layout:
        recipe = CocktailRecipe.from_json_file(args.recipe)
        plan = plan_poster_fallback(recipe, args.style, title_override=args.cocktail)
        if args.emphasis:
            plan.emphasis = args.emphasis
        if args.layout:
            plan.layout_variant = args.layout
        svg = make_poster_from_file(
            args.recipe, style=args.style, title_override=args.cocktail, plan=plan,
        )
    else:
        svg = make_poster_from_file(
            args.recipe, style=args.style, title_override=args.cocktail, use_llm=args.use_llm,
        )

    Path(args.out).write_text(svg, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
