from __future__ import annotations

from .models import CocktailRecipe, PosterLayoutPlan, PosterStyleName


def plan_poster_fallback(
    recipe: CocktailRecipe, style: str | PosterStyleName
) -> PosterLayoutPlan:
    style_name = PosterStyleName(str(style))
    subtitle = f"{recipe.glass.title()} glass"
    garnish_note = f"Garnish: {recipe.garnish}" if recipe.garnish else None
    return PosterLayoutPlan(
        title=recipe.name,
        subtitle=subtitle,
        style=style_name,
        hero_shape=recipe.glass,
        garnish_note=garnish_note,
        emphasis="balanced",
    )


def build_pydanticai_agent(model: str = "openai:gpt-4o"):
    from pydantic_ai import Agent

    return Agent(
        model=model,
        output_type=PosterLayoutPlan,
        instructions=(
            "You are an art director for SVG cocktail posters. Return only typed "
            "layout data. Use the requested supported style and do not write SVG."
        ),
    )
