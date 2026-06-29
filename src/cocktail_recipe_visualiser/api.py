from __future__ import annotations

from pathlib import Path

from .models import CocktailRecipe, PosterStyleName
from .planner import plan_poster_fallback, plan_poster_with_llm_sync
from .renderer import render_poster_svg


def make_poster(
    recipe: CocktailRecipe,
    style: str | PosterStyleName = "minimal",
    *,
    title_override: str | None = None,
    use_llm: bool = False,
    llm_model: str = "deepseek:deepseek-chat",
) -> str:
    if use_llm:
        plan = plan_poster_with_llm_sync(
            recipe, style, model=llm_model, title_override=title_override
        )
    else:
        plan = plan_poster_fallback(recipe, style, title_override=title_override)
    return render_poster_svg(recipe, plan)


def make_poster_from_file(
    path: str | Path,
    style: str | PosterStyleName = "minimal",
    *,
    title_override: str | None = None,
    use_llm: bool = False,
    llm_model: str = "deepseek:deepseek-chat",
) -> str:
    recipe = CocktailRecipe.from_json_file(path)
    return make_poster(
        recipe, style, title_override=title_override, use_llm=use_llm, llm_model=llm_model
    )
