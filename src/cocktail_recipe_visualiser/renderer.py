from __future__ import annotations

from xml.etree.ElementTree import Element, tostring

from .components import (
    POSTER_SIZE,
    add_background,
    add_frame,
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
    add_glass_icon(root, plan, tokens)
    add_recipe_sections(root, recipe, plan, tokens)
    return tostring(root, encoding="unicode")
