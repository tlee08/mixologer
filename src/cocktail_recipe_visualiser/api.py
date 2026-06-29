from __future__ import annotations

from pathlib import Path

from .models import CocktailRecipe, PosterStyleName
from .planner import plan_poster_fallback
from .renderer import render_poster_svg


def make_poster(recipe: CocktailRecipe, style: str | PosterStyleName = "minimal") -> str:
    plan = plan_poster_fallback(recipe, style)
    return render_poster_svg(recipe, plan)


def make_poster_from_file(path: str | Path, style: str | PosterStyleName = "minimal") -> str:
    recipe = CocktailRecipe.from_json_file(path)
    return make_poster(recipe, style)
