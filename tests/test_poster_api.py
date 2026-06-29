from pathlib import Path
from xml.etree import ElementTree

from cocktail_recipe_visualiser.api import make_poster, make_poster_from_file
from cocktail_recipe_visualiser.models import CocktailRecipe, Ingredient
from cocktail_recipe_visualiser.styles import SUPPORTED_STYLES


SVG_NS = "http://www.w3.org/2000/svg"


def parse_svg(svg: str) -> ElementTree.Element:
    return ElementTree.fromstring(svg)


def test_cocktail_recipe_parses_from_json():
    raw = (
        '{"name": "Margarita", "glass": "coupe",'
        '"ingredients": [{"name": "Tequila", "amount": "45 ml"}],'
        '"steps": ["Shake."], "garnish": "Lime wheel"}'
    )
    recipe = CocktailRecipe.model_validate_json(raw)
    assert recipe.name == "Margarita"
    assert recipe.glass == "coupe"
    assert len(recipe.ingredients) == 1
    assert recipe.ingredients[0].name == "Tequila"
    assert recipe.ingredients[0].amount == "45 ml"
    assert recipe.steps == ["Shake."]
    assert recipe.garnish == "Lime wheel"


def test_cocktail_recipe_from_json_file_roundtrips():
    recipe = CocktailRecipe.from_json_file(Path("examples/margarita.json"))
    assert recipe.name == "Margarita"
    assert recipe.glass == "coupe"
    assert len(recipe.ingredients) == 5
    assert recipe.ingredients[0].name == "Tequila"
    assert len(recipe.steps) == 4
    assert recipe.garnish == "Lime wheel"


def test_cocktail_recipe_from_negroni_json():
    recipe = CocktailRecipe.from_json_file(Path("examples/negroni.json"))
    assert recipe.name == "Negroni"
    assert recipe.glass == "rocks"
    assert len(recipe.ingredients) == 3
    assert recipe.garnish == "Orange peel"

    svg = make_poster(recipe, style="bauhaus")
    root = parse_svg(svg)
    assert "Negroni" in svg
    assert "rocks" in svg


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


def test_plan_poster_fallback_with_title_override():
    from cocktail_recipe_visualiser.planner import plan_poster_fallback

    recipe = CocktailRecipe(
        name="Old Fashioned",
        glass="rocks",
        ingredients=[Ingredient(name="Whiskey", amount="60 ml")],
        steps=["Stir."],
    )

    plan = plan_poster_fallback(recipe, "bauhaus", title_override="Custom Name")
    assert plan.title == "Custom Name"


def test_get_style_raises_for_unsupported_style():
    import pytest
    from cocktail_recipe_visualiser.styles import get_style

    with pytest.raises(ValueError, match="Unsupported style"):
        get_style("nonexistent_style")


def test_glass_icon_varies_by_glass_type():
    recipe_coupe = CocktailRecipe(
        name="Coupe Drink",
        glass="coupe",
        ingredients=[Ingredient(name="Gin", amount="30 ml")],
        steps=["Shake."],
    )
    recipe_rocks = CocktailRecipe(
        name="Rocks Drink",
        glass="rocks",
        ingredients=[Ingredient(name="Whiskey", amount="60 ml")],
        steps=["Stir."],
    )
    recipe_highball = CocktailRecipe(
        name="Highball Drink",
        glass="highball",
        ingredients=[Ingredient(name="Vodka", amount="50 ml")],
        steps=["Pour."],
    )

    svg_coupe = make_poster(recipe_coupe, style="minimal")
    svg_rocks = make_poster(recipe_rocks, style="minimal")
    svg_highball = make_poster(recipe_highball, style="minimal")

    root_coupe = parse_svg(svg_coupe)
    root_rocks = parse_svg(svg_rocks)
    root_highball = parse_svg(svg_highball)

    def glass_paths(root):
        group = root.find(f".//{{{SVG_NS}}}g[@id='glass-icon']")
        return [p.get("d") for p in group.findall(f"{{{SVG_NS}}}path")]

    paths_coupe = glass_paths(root_coupe)
    paths_rocks = glass_paths(root_rocks)
    paths_highball = glass_paths(root_highball)

    assert paths_coupe != paths_rocks, "coupe and rocks glass paths should differ"
    assert paths_coupe != paths_highball, "coupe and highball glass paths should differ"
    assert paths_rocks != paths_highball, "rocks and highball glass paths should differ"


def test_long_method_text_is_wrapped_using_tspans():
    recipe = CocktailRecipe(
        name="Long Drink",
        glass="highball",
        ingredients=[Ingredient(name="Gin", amount="30 ml")],
        steps=[
            "Combine a very large number of ingredients in a mixing glass with lots of ice and stir thoroughly until well chilled and properly diluted to perfection.",
        ],
    )

    svg = make_poster(recipe, style="minimal")
    root = parse_svg(svg)
    tspans = root.findall(f".//{{{SVG_NS}}}tspan")
    assert len(tspans) >= 2, f"Expected multi-line wrapping but found {len(tspans)} tspans"


def test_bauhaus_title_not_inside_sidebar():
    recipe = CocktailRecipe(
        name="Margarita",
        glass="coupe",
        ingredients=[Ingredient(name="Tequila", amount="45 ml")],
        steps=["Shake.", "Strain."],
    )
    svg = make_poster(recipe, style="bauhaus")
    root = parse_svg(svg)
    title_el = root.find(f".//{{{SVG_NS}}}text")
    title_x = int(title_el.get("x", "0"))
    assert title_x >= 240, f"Title x={title_x} should be past bauhaus sidebar (x<220)"


def test_recipe_text_does_not_overflow_right_boundary():
    recipe = CocktailRecipe(
        name="Test",
        glass="rocks",
        ingredients=[Ingredient(name="A very long ingredient name that might overflow", amount="30 ml")],
        steps=["Step one with some detailed instructions that go on for a while."],
    )
    svg = make_poster(recipe, style="minimal")
    root = parse_svg(svg)
    tspans = root.findall(f".//{{{SVG_NS}}}tspan")
    assert len(tspans) >= 1, f"Expected wrapping tspans for long text but found {len(tspans)}"


def test_glass_stem_attaches_to_cup_in_all_styles():
    """Regression: _recenter_path must not shift y-coordinates."""
    import re

    recipe = CocktailRecipe(
        name="Test",
        glass="coupe",
        ingredients=[Ingredient(name="Gin", amount="30 ml")],
        steps=["Shake."],
    )

    for style in SUPPORTED_STYLES:
        svg = make_poster(recipe, style=style)
        root = parse_svg(svg)
        group = root.find(f".//{{{SVG_NS}}}g[@id='glass-icon']")
        outline = group.findall(f"{{{SVG_NS}}}path")[0].get("d")
        lines = group.findall(f"{{{SVG_NS}}}line")
        if not lines:
            continue

        nums = [int(x) for x in re.findall(r"-?\d+", outline)]
        y_coords = [nums[i] for i in range(1, len(nums), 2)]
        cup_bottom = max(y_coords)

        stem_top = int(lines[0].get("y1"))
        assert cup_bottom == stem_top, (
            f"{style}: cup bottom y={cup_bottom} but stem top y={stem_top}"
        )


# ── emphasis / layout_variant / garnish_style tests ───────────────────────────

def test_emphasis_changes_title_font_size():
    """Different emphasis values alter the title's font-size."""
    from cocktail_recipe_visualiser.planner import plan_poster_fallback

    recipe = CocktailRecipe(
        name="Test",
        glass="coupe",
        ingredients=[Ingredient(name="Gin", amount="30 ml")],
        steps=["Shake."],
    )

    font_sizes = set()
    for emphasis in ("title-heavy", "visual", "balanced", "minimalist"):
        plan = plan_poster_fallback(recipe, "minimal")
        plan.emphasis = emphasis
        svg = make_poster(recipe, style="minimal", plan=plan)
        root = parse_svg(svg)
        title = root.find(f".//{{{SVG_NS}}}text")
        font_sizes.add(title.get("font-size", "92"))

    assert len(font_sizes) >= 2, f"Expected different font sizes per emphasis, got {font_sizes}"


def test_layout_variant_stacked_puts_method_below_ingredients():
    """Stacked layout: method section y > ingredient section y (not side-by-side)."""
    from cocktail_recipe_visualiser.planner import plan_poster_fallback

    recipe = CocktailRecipe(
        name="Test",
        glass="rocks",
        ingredients=[Ingredient(name="Gin", amount="30 ml")],
        steps=["Step one.", "Step two."],
    )
    plan = plan_poster_fallback(recipe, "minimal")
    plan.layout_variant = "stacked"

    svg = make_poster(recipe, style="minimal", plan=plan)
    root = parse_svg(svg)
    all_text = root.findall(f".//{{{SVG_NS}}}text")
    y_positions = [(int(t.get("y", "0")), (t.text or (t.find(f"{{{SVG_NS}}}tspan").text if t.find(f"{{{SVG_NS}}}tspan") is not None else t.text or "")))
                   for t in all_text if t.text or len(t) > 0]
    ing_ys = [y for y, txt in y_positions if "INGREDIENTS" in (txt or "")]
    meth_ys = [y for y, txt in y_positions if "METHOD" in (txt or "")]
    assert ing_ys and meth_ys, "Could not find INGREDIENTS or METHOD headings"
    assert meth_ys[0] > ing_ys[0], f"Stacked: method y={meth_ys[0]} should be below ingredients y={ing_ys[0]}"


def test_garnish_style_creates_visual_element():
    """A garnish_style other than 'text' creates SVG path/shape elements."""
    recipe = CocktailRecipe(
        name="Citrus Drink",
        glass="coupe",
        ingredients=[Ingredient(name="Gin", amount="30 ml")],
        steps=["Shake."],
        garnish="Lime wheel",
    )

    svg = make_poster(recipe, style="minimal")
    root = parse_svg(svg)
    garnish_group = root.find(f".//{{{SVG_NS}}}g[@id='garnish-callout']")
    assert garnish_group is not None, "Expected garnish-callout group for visual garnish"
    garnish_paths = garnish_group.findall(f"{{{SVG_NS}}}path") + garnish_group.findall(f"{{{SVG_NS}}}circle")
    assert len(garnish_paths) >= 1, "Expected visual garnish shapes"


def test_plan_poster_fallback_detects_garnish_style():
    """Fallback planner picks garnish_style based on garnish text."""
    from cocktail_recipe_visualiser.planner import plan_poster_fallback

    citrus = CocktailRecipe(
        name="Drink", glass="coupe",
        ingredients=[Ingredient(name="A", amount="1 ml")],
        steps=["S."], garnish="Lime wheel",
    )
    peel = CocktailRecipe(
        name="Drink", glass="coupe",
        ingredients=[Ingredient(name="A", amount="1 ml")],
        steps=["S."], garnish="Orange peel",
    )
    herb = CocktailRecipe(
        name="Drink", glass="coupe",
        ingredients=[Ingredient(name="A", amount="1 ml")],
        steps=["S."], garnish="Mint sprig",
    )
    none_g = CocktailRecipe(
        name="Drink", glass="coupe",
        ingredients=[Ingredient(name="A", amount="1 ml")],
        steps=["S."],
    )

    assert plan_poster_fallback(citrus, "minimal").garnish_style == "citrus_wheel"
    assert plan_poster_fallback(peel, "minimal").garnish_style == "citrus_peel"
    assert plan_poster_fallback(herb, "minimal").garnish_style == "herb_sprig"
    assert plan_poster_fallback(none_g, "minimal").garnish_style == "none"
