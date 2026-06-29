from __future__ import annotations

from collections.abc import Iterable
from xml.etree.ElementTree import Element, SubElement

from .models import CocktailRecipe, PosterLayoutPlan, StyleTokens


POSTER_SIZE = (1200, 1800)


def add_background(root: Element, tokens: StyleTokens) -> None:
    SubElement(root, "rect", {"x": "0", "y": "0", "width": "1200", "height": "1800", "fill": tokens.background})


def add_frame(root: Element, tokens: StyleTokens) -> None:
    if tokens.frame == "ornate":
        SubElement(root, "rect", {"x": "70", "y": "70", "width": "1060", "height": "1660", "fill": "none", "stroke": tokens.accent, "stroke-width": "8"})
        SubElement(root, "rect", {"x": "105", "y": "105", "width": "990", "height": "1590", "fill": "none", "stroke": tokens.accent, "stroke-width": "2"})
    elif tokens.frame == "technical":
        for x in range(0, POSTER_SIZE[0], 120):
            SubElement(root, "line", {"x1": str(x), "y1": "0", "x2": str(x), "y2": "1800", "stroke": tokens.muted, "stroke-width": "1"})
        for y in range(0, POSTER_SIZE[1], 120):
            SubElement(root, "line", {"x1": "0", "y1": str(y), "x2": "1200", "y2": str(y), "stroke": tokens.muted, "stroke-width": "1"})
        SubElement(root, "rect", {"x": "60", "y": "60", "width": "1080", "height": "1680", "fill": "none", "stroke": tokens.accent, "stroke-width": "3"})
    elif tokens.frame == "asymmetric":
        SubElement(root, "rect", {"x": "0", "y": "0", "width": "220", "height": "1800", "fill": tokens.muted})
        SubElement(root, "circle", {"cx": "1010", "cy": "250", "r": "110", "fill": tokens.secondary})
        SubElement(root, "rect", {"x": "890", "y": "1410", "width": "210", "height": "210", "fill": tokens.accent})
    else:
        SubElement(root, "line", {"x1": "120", "y1": "150", "x2": "1080", "y2": "150", "stroke": tokens.accent, "stroke-width": "2"})
        SubElement(root, "line", {"x1": "120", "y1": "1650", "x2": "1080", "y2": "1650", "stroke": tokens.accent, "stroke-width": "2"})


def add_title_block(
    root: Element, plan: PosterLayoutPlan, tokens: StyleTokens
) -> None:
    title = SubElement(root, "text", {"x": "120", "y": "250", "fill": tokens.ink, "font-size": "92", "font-family": tokens.font_family, "font-weight": "700"})
    title.text = plan.title
    subtitle = SubElement(root, "text", {"x": "125", "y": "320", "fill": tokens.accent, "font-size": "34", "font-family": tokens.font_family})
    subtitle.text = plan.subtitle


def add_glass_icon(
    root: Element, plan: PosterLayoutPlan, tokens: StyleTokens
) -> None:
    glass = plan.hero_shape.lower()
    shape = GLASS_SHAPES.get(glass, GLASS_SHAPES["coupe"])

    group = SubElement(root, "g", {"id": "glass-icon"})
    SubElement(group, "path", {
        "d": shape["outline"],
        "fill": "none", "stroke": tokens.ink, "stroke-width": "10",
    })
    SubElement(group, "path", {
        "d": shape["fill"],
        "fill": tokens.accent, "opacity": "0.38",
    })
    if "stem" in shape:
        SubElement(group, "line", {
            "x1": str(shape["stem"][0]), "y1": str(shape["stem"][1]),
            "x2": str(shape["stem"][2]), "y2": str(shape["stem"][3]),
            "stroke": tokens.ink, "stroke-width": "10",
        })
    if "base" in shape:
        SubElement(group, "line", {
            "x1": str(shape["base"][0]), "y1": str(shape["base"][1]),
            "x2": str(shape["base"][2]), "y2": str(shape["base"][3]),
            "stroke": tokens.ink, "stroke-width": "10",
        })
    label = SubElement(group, "text", {
        "x": str(shape["label_x"]), "y": str(shape["label_y"]),
        "fill": tokens.ink, "font-size": "28", "font-family": tokens.font_family,
    })
    label.text = plan.hero_shape


GLASS_SHAPES = {
    "coupe": {
        "outline": "M430 430 L770 430 L710 900 L490 900 Z",
        "fill": "M500 570 L700 570 L675 830 L525 830 Z",
        "stem": (600, 900, 600, 1050),
        "base": (495, 1050, 705, 1050),
        "label_x": 460,
        "label_y": 1125,
    },
    "rocks": {
        "outline": "M420 430 L780 430 L740 700 L460 700 Z",
        "fill": "M475 520 L725 520 L700 660 L500 660 Z",
        "base": (460, 700, 740, 700),
        "label_x": 460,
        "label_y": 770,
    },
    "highball": {
        "outline": "M495 350 L705 350 L680 970 L520 970 Z",
        "fill": "M520 480 L680 480 L665 920 L535 920 Z",
        "base": (520, 970, 680, 970),
        "label_x": 460,
        "label_y": 1040,
    },
    "martini": {
        "outline": "M400 430 L800 430 L600 730 Z",
        "fill": "M460 480 L740 480 L600 690 Z",
        "stem": (600, 730, 600, 1050),
        "base": (500, 1050, 700, 1050),
        "label_x": 460,
        "label_y": 1125,
    },
}


def add_text_list(
    root: Element,
    heading: str,
    lines: Iterable[str],
    *,
    x: int,
    y: int,
    tokens: StyleTokens,
) -> None:
    heading_node = SubElement(root, "text", {"x": str(x), "y": str(y), "fill": tokens.accent, "font-size": "34", "font-family": tokens.font_family, "font-weight": "700"})
    heading_node.text = heading.upper()
    current_y = y + 58
    for line in lines:
        node = SubElement(root, "text", {"x": str(x), "y": str(current_y), "fill": tokens.ink, "font-size": "30", "font-family": tokens.font_family})
        node.text = line
        current_y += 48


def add_recipe_sections(
    root: Element,
    recipe: CocktailRecipe,
    plan: PosterLayoutPlan,
    tokens: StyleTokens,
) -> None:
    ingredient_lines = [f"{item.amount}  {item.name}" for item in recipe.ingredients]
    method_lines = [f"{index}. {step}" for index, step in enumerate(recipe.steps, start=1)]
    add_text_list(root, plan.ingredient_heading, ingredient_lines, x=120, y=1230, tokens=tokens)
    add_text_list(root, plan.method_heading, method_lines, x=620, y=1230, tokens=tokens)
    if plan.garnish_note:
        node = SubElement(root, "text", {"x": "120", "y": "1620", "fill": tokens.accent, "font-size": "30", "font-family": tokens.font_family})
        node.text = plan.garnish_note
