from __future__ import annotations

from xml.etree.ElementTree import Element, tostring

from .components import (
    POSTER_SIZE,
    add_background,
    add_frame,
    add_garnish_callout,
    add_glass_icon,
    add_recipe_sections,
    add_title_block,
)
from .models import CocktailRecipe, PosterLayoutPlan
from .styles import get_style


def render_poster_svg(recipe: CocktailRecipe, plan: PosterLayoutPlan) -> str:
    tokens = get_style(plan.style)
    root = Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "width": str(POSTER_SIZE[0]),
            "height": str(POSTER_SIZE[1]),
            "viewBox": f"0 0 {POSTER_SIZE[0]} {POSTER_SIZE[1]}",
            "role": "img",
        },
    )
    add_background(root, tokens)
    add_frame(root, tokens)
    add_title_block(root, plan, tokens)
    glass_bottom = add_glass_icon(root, plan, tokens)
    _ensure_glass_bottom(glass_bottom)
    garnish_after_y = add_recipe_sections(root, recipe, plan, tokens)
    add_garnish_callout(root, plan, tokens, garnish_after_y)
    return tostring(root, encoding="unicode")


def _ensure_glass_bottom(_glass_bottom: int) -> None:
    """Placeholder for future glass-aware section positioning."""
