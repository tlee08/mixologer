from pathlib import Path
from xml.etree import ElementTree

from cocktail_recipe_visualiser.api import make_poster, make_poster_from_file
from cocktail_recipe_visualiser.models import CocktailRecipe, Ingredient
from cocktail_recipe_visualiser.styles import SUPPORTED_STYLES


def parse_svg(svg: str) -> ElementTree.Element:
    return ElementTree.fromstring(svg)


def test_supported_styles_are_the_initial_four():
    assert set(SUPPORTED_STYLES) == {"bauhaus", "art_deco", "minimal", "blueprint"}


def test_make_poster_returns_valid_svg_for_each_style():
    recipe = CocktailRecipe(
        name="Negroni",
        glass="rocks",
        ingredients=[
            Ingredient(name="Gin", amount="30 ml"),
            Ingredient(name="Campari", amount="30 ml"),
            Ingredient(name="Sweet vermouth", amount="30 ml"),
        ],
        steps=["Stir with ice.", "Strain over a large cube.", "Garnish with orange."],
        garnish="Orange peel",
    )

    for style in SUPPORTED_STYLES:
        svg = make_poster(recipe, style=style)
        root = parse_svg(svg)
        assert root.tag.endswith("svg")
        assert root.attrib["viewBox"] == "0 0 1200 1800"
        assert recipe.name in svg
        assert "<image" not in svg
        assert "<script" not in svg


def test_make_poster_from_file_loads_recipe_json():
    svg = make_poster_from_file(Path("examples/margarita.json"), style="bauhaus")

    root = parse_svg(svg)
    assert root.tag.endswith("svg")
    assert "Margarita" in svg


def test_plan_poster_fallback_produces_plan_for_each_style():
    from cocktail_recipe_visualiser.planner import plan_poster_fallback

    recipe = CocktailRecipe(
        name="Old Fashioned",
        glass="rocks",
        ingredients=[
            Ingredient(name="Whiskey", amount="60 ml"),
            Ingredient(name="Sugar syrup", amount="5 ml"),
            Ingredient(name="Angostura", amount="2 dashes"),
        ],
        steps=["Stir.", "Strain.", "Express orange."],
        garnish="Orange twist",
    )

    for style in SUPPORTED_STYLES:
        plan = plan_poster_fallback(recipe, style)
        assert plan.title == recipe.name
        assert plan.style.value == style
        assert plan.hero_shape == recipe.glass
        assert plan.ingredient_heading == "Ingredients"
        assert plan.method_heading == "Method"
        assert plan.garnish_note == "Garnish: Orange twist"
        assert plan.emphasis == "balanced"


def test_plan_poster_fallback_no_garnish():
    from cocktail_recipe_visualiser.planner import plan_poster_fallback

    recipe = CocktailRecipe(
        name="No Garnish Drink",
        glass="highball",
        ingredients=[
            Ingredient(name="Vodka", amount="50 ml"),
            Ingredient(name="Soda", amount="top"),
        ],
        steps=["Pour. Serve."],
    )

    plan = plan_poster_fallback(recipe, "minimal")
    assert plan.garnish_note is None
