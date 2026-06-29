from __future__ import annotations

import logging

from .models import CocktailRecipe, PosterLayoutPlan, PosterStyleName

logger = logging.getLogger(__name__)


def plan_poster_fallback(
    recipe: CocktailRecipe,
    style: str | PosterStyleName,
    *,
    title_override: str | None = None,
) -> PosterLayoutPlan:
    style_name = PosterStyleName(str(style))
    title = title_override or recipe.name
    subtitle = f"{recipe.glass.title()} glass"
    garnish_note = f"Garnish: {recipe.garnish}" if recipe.garnish else None
    return PosterLayoutPlan(
        title=title,
        subtitle=subtitle,
        style=style_name,
        hero_shape=recipe.glass,
        garnish_note=garnish_note,
        emphasis="balanced",
    )


def _build_planning_agent(model: str = "deepseek:deepseek-chat"):
    from pydantic_ai import Agent

    return Agent(
        model=model,
        output_type=PosterLayoutPlan,
        instructions=(
            "You are an art director for SVG cocktail posters. "
            "Return only typed layout data matching the PosterLayoutPlan schema. "
            "Use the exact supported style name provided. Do not write SVG."
        ),
    )


async def plan_poster_with_llm(
    recipe: CocktailRecipe,
    style: str | PosterStyleName,
    *,
    model: str = "deepseek:deepseek-chat",
    title_override: str | None = None,
) -> PosterLayoutPlan:
    style_name = PosterStyleName(str(style))
    display_name = title_override or recipe.name
    prompt = (
        f"Create a poster layout for a cocktail named {display_name!r}. "
        f"Style: {style_name.value}. "
        f"Glass: {recipe.glass}. "
        f"Ingredients: {[i.model_dump() for i in recipe.ingredients]}. "
        f"Steps: {recipe.steps}. "
        f"Garnish: {recipe.garnish or 'none'}."
    )
    try:
        agent = _build_planning_agent(model)
        result = await agent.run(prompt)
        output = result.output
        if isinstance(output, PosterLayoutPlan):
            output.style = style_name
            return output
    except Exception:
        logger.debug("PydanticAI planning failed, using fallback", exc_info=True)
    logger.info("Falling back to deterministic planner for style=%s", style_name.value)
    return plan_poster_fallback(recipe, style_name, title_override=title_override)


def plan_poster_with_llm_sync(
    recipe: CocktailRecipe,
    style: str | PosterStyleName,
    *,
    model: str = "deepseek:deepseek-chat",
    title_override: str | None = None,
) -> PosterLayoutPlan:
    import asyncio

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(
            plan_poster_with_llm(recipe, style, model=model, title_override=title_override)
        )

    import concurrent.futures

    with concurrent.futures.ThreadPoolExecutor() as pool:
        future = pool.submit(
            asyncio.run,
            plan_poster_with_llm(recipe, style, model=model, title_override=title_override),
        )
        return future.result()


def build_pydanticai_agent(model: str = "deepseek:deepseek-chat"):
    """Public alias kept for backward compatibility and documentation."""
    return _build_planning_agent(model)
