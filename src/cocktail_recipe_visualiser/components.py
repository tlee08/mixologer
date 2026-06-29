from __future__ import annotations

import math
from collections.abc import Iterable
from xml.etree.ElementTree import Element, SubElement

from .models import CocktailRecipe, PosterLayoutPlan, StyleTokens


POSTER_SIZE = (1200, 1800)
SVG_NS = "http://www.w3.org/2000/svg"

# ── frame-aware layout margins ──────────────────────────────────────────────

_FRAME_MARGIN_LEFT: dict[str, int] = {
    "asymmetric": 260,  # past the 220px bauhaus sidebar + 40px gap
    "ornate": 150,       # past the 105px inner border + 45px gap
    "technical": 120,
    "quiet": 120,
}

_FRAME_MARGIN_RIGHT: dict[str, int] = {
    "asymmetric": 40,
    "ornate": 140,
    "technical": 120,
    "quiet": 120,
}

_GLASS_CENTER_X: dict[str, int] = {
    "asymmetric": 730,  # centred in remaining ~920px
    "ornate": 600,
    "technical": 600,
    "quiet": 600,
}


def _margin_left(frame: str) -> int:
    return _FRAME_MARGIN_LEFT.get(frame, 120)


def _margin_right(frame: str) -> int:
    return _FRAME_MARGIN_RIGHT.get(frame, 120)


def _glass_center_x(frame: str) -> int:
    return _GLASS_CENTER_X.get(frame, 600)


def _content_width(frame: str) -> int:
    return POSTER_SIZE[0] - _margin_left(frame) - _margin_right(frame)


# ── text wrapping ────────────────────────────────────────────────────────────

def wrap_text(
    text: str,
    max_chars: int = 32,
) -> list[str]:
    """Break *text* into lines no longer than *max_chars* at word boundaries."""
    if len(text) <= max_chars:
        return [text]

    words = text.split()
    lines: list[str] = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


_CHAR_WIDTH_PROPORTIONAL = 0.55
_CHAR_WIDTH_MONOSPACE = 0.62


def _max_chars_for_width(font_size: int, available_width: int, font_family: str) -> int:
    ratio = _CHAR_WIDTH_MONOSPACE if "mono" in font_family.lower() else _CHAR_WIDTH_PROPORTIONAL
    return max(12, math.floor(available_width / (font_size * ratio)))


# ── emphasis-driven scaling ───────────────────────────────────────────────────

_EMPHASIS_TITLE_SIZE: dict[str, int] = {
    "title-heavy": 110,
    "visual": 72,
    "balanced": 92,
    "minimalist": 64,
}

_EMPHASIS_TITLE_Y: dict[str, int] = {
    "title-heavy": 220,
    "visual": 180,
    "balanced": 250,
    "minimalist": 300,
}

_EMPHASIS_SUBTITLE_Y: dict[str, int] = {
    "title-heavy": 300,
    "visual": 250,
    "balanced": 320,
    "minimalist": 360,
}

_EMPHASIS_LIST_START_Y: dict[str, int] = {
    "title-heavy": 1150,
    "visual": 1200,
    "balanced": 1230,
    "minimalist": 1320,
}


def _emphasis_title_size(emp: str) -> int:
    return _EMPHASIS_TITLE_SIZE.get(emp, 92)


def _emphasis_title_y(emp: str) -> int:
    return _EMPHASIS_TITLE_Y.get(emp, 250)


def _emphasis_subtitle_y(emp: str) -> int:
    return _EMPHASIS_SUBTITLE_Y.get(emp, 320)


def _emphasis_list_start_y(emp: str) -> int:
    return _EMPHASIS_LIST_START_Y.get(emp, 1230)


# ── background ────────────────────────────────────────────────────────────────

def add_background(root: Element, tokens: StyleTokens) -> None:
    SubElement(root, "rect", {
        "x": "0", "y": "0",
        "width": str(POSTER_SIZE[0]), "height": str(POSTER_SIZE[1]),
        "fill": tokens.background,
    })


# ── frame ────────────────────────────────────────────────────────────────────

def add_frame(root: Element, tokens: StyleTokens) -> None:
    if tokens.frame == "ornate":
        SubElement(root, "rect", {
            "x": "70", "y": "70", "width": "1060", "height": "1660",
            "fill": "none", "stroke": tokens.accent, "stroke-width": "8",
        })
        SubElement(root, "rect", {
            "x": "105", "y": "105", "width": "990", "height": "1590",
            "fill": "none", "stroke": tokens.accent, "stroke-width": "2",
        })
    elif tokens.frame == "technical":
        for x in range(0, POSTER_SIZE[0], 120):
            SubElement(root, "line", {
                "x1": str(x), "y1": "0",
                "x2": str(x), "y2": str(POSTER_SIZE[1]),
                "stroke": tokens.muted, "stroke-width": "1",
            })
        for y in range(0, POSTER_SIZE[1], 120):
            SubElement(root, "line", {
                "x1": "0", "y1": str(y),
                "x2": str(POSTER_SIZE[0]), "y2": str(y),
                "stroke": tokens.muted, "stroke-width": "1",
            })
        SubElement(root, "rect", {
            "x": "60", "y": "60", "width": "1080", "height": "1680",
            "fill": "none", "stroke": tokens.accent, "stroke-width": "3",
        })
    elif tokens.frame == "asymmetric":
        SubElement(root, "rect", {
            "x": "0", "y": "0", "width": "220", "height": str(POSTER_SIZE[1]),
            "fill": tokens.muted,
        })
        SubElement(root, "circle", {
            "cx": "1010", "cy": "250", "r": "110", "fill": tokens.secondary,
        })
        SubElement(root, "rect", {
            "x": "890", "y": "1410", "width": "210", "height": "210",
            "fill": tokens.accent,
        })
    else:
        SubElement(root, "line", {
            "x1": "120", "y1": "150", "x2": "1080", "y2": "150",
            "stroke": tokens.accent, "stroke-width": "2",
        })
        SubElement(root, "line", {
            "x1": "120", "y1": str(POSTER_SIZE[1] - 150),
            "x2": "1080", "y2": str(POSTER_SIZE[1] - 150),
            "stroke": tokens.accent, "stroke-width": "2",
        })


# ── title block ──────────────────────────────────────────────────────────────

def add_title_block(
    root: Element, plan: PosterLayoutPlan, tokens: StyleTokens
) -> None:
    ml = _margin_left(tokens.frame)
    emp = plan.emphasis
    title_size = _emphasis_title_size(emp)
    title_y = _emphasis_title_y(emp)
    subtitle_y = _emphasis_subtitle_y(emp)

    title = SubElement(root, "text", {
        "x": str(ml), "y": str(title_y),
        "fill": tokens.ink, "font-size": str(title_size), "font-family": tokens.font_family,
        "font-weight": "700",
    })
    title.text = plan.title
    subtitle = SubElement(root, "text", {
        "x": str(ml + 5), "y": str(subtitle_y),
        "fill": tokens.accent, "font-size": "34", "font-family": tokens.font_family,
    })
    subtitle.text = plan.subtitle


# ── glass icon ───────────────────────────────────────────────────────────────

def add_glass_icon(
    root: Element, plan: PosterLayoutPlan, tokens: StyleTokens
) -> int:
    """Add glass silhouette. Returns the y at which the glass visual region ends."""
    glass = plan.hero_shape.lower()
    shape = GLASS_SHAPES.get(glass, GLASS_SHAPES["coupe"])
    cx = _glass_center_x(tokens.frame)

    group = SubElement(root, "g", {"id": "glass-icon"})
    SubElement(group, "path", {
        "d": _recenter_path(shape["outline"], cx),
        "fill": "none", "stroke": tokens.ink, "stroke-width": "10",
    })
    SubElement(group, "path", {
        "d": _recenter_path(shape["fill"], cx),
        "fill": tokens.accent, "opacity": "0.38",
    })

    if "stem" in shape:
        dx = cx - 600
        stem = shape["stem"]
        SubElement(group, "line", {
            "x1": str(stem[0] + dx), "y1": str(stem[1]),
            "x2": str(stem[2] + dx), "y2": str(stem[3]),
            "stroke": tokens.ink, "stroke-width": "10",
        })
    if "base" in shape:
        dx = cx - 600
        base = shape["base"]
        SubElement(group, "line", {
            "x1": str(base[0] + dx), "y1": str(base[1]),
            "x2": str(base[2] + dx), "y2": str(base[3]),
            "stroke": tokens.ink, "stroke-width": "10",
        })

    label_y = shape["label_y"]
    label = SubElement(group, "text", {
        "x": str(cx - 140), "y": str(label_y),
        "fill": tokens.ink, "font-size": "28", "font-family": tokens.font_family,
    })
    label.text = plan.hero_shape
    return label_y + 50


def _recenter_path(d: str, cx: int) -> str:
    """Shift a path string horizontally so its centre lands at *cx*."""
    dx = cx - 600
    if dx == 0:
        return d

    import re
    normalized = re.sub(r"([A-Za-z])([\d.\-])", r"\1 \2", d)
    parts = normalized.split()
    result: list[str] = []
    coord_index = 0
    for token in parts:
        try:
            num = float(token)
            if coord_index % 2 == 0:
                result.append(str(int(num + dx)))
            else:
                result.append(str(int(num)))
            coord_index += 1
        except ValueError:
            result.append(token)
            coord_index = 0
    return " ".join(result)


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


# ── text list with wrapping ──────────────────────────────────────────────────

def _add_wrapped_text_element(
    root: Element,
    text: str,
    *,
    x: int,
    y: int,
    max_chars: int,
    font_size: int,
    font_family: str,
    fill: str,
    leading: int,
    bold: bool = False,
) -> int:
    """Add a wrapped multi-line <text> element. Returns the next free y."""
    lines = wrap_text(text, max_chars)
    if len(lines) == 1:
        node = SubElement(root, "text", {
            "x": str(x), "y": str(y),
            "fill": fill, "font-size": str(font_size), "font-family": font_family,
            **({"font-weight": "700"} if bold else {}),
        })
        node.text = lines[0]
        return y + leading

    text_el = SubElement(root, "text", {
        "x": str(x), "y": str(y),
        "fill": fill, "font-size": str(font_size), "font-family": font_family,
        **({"font-weight": "700"} if bold else {}),
    })
    for idx, line in enumerate(lines):
        tspan = SubElement(text_el, "tspan", {"x": str(x)})
        if idx > 0:
            tspan.set("dy", str(leading))
        tspan.text = line
    return y + leading * len(lines)


def add_text_list(
    root: Element,
    heading: str,
    lines: Iterable[str],
    *,
    x: int,
    y: int,
    tokens: StyleTokens,
    heading_font_size: int = 34,
    body_font_size: int = 30,
    body_leading: int = 48,
    heading_leading: int = 58,
) -> int:
    """Add a headed list. Returns the y after the last list line."""
    available_w = POSTER_SIZE[0] - x - _margin_right(tokens.frame)
    max_heading_chars = _max_chars_for_width(heading_font_size, available_w, tokens.font_family)
    max_body_chars = _max_chars_for_width(body_font_size, available_w, tokens.font_family)

    cy = _add_wrapped_text_element(
        root, heading.upper(),
        x=x, y=y, max_chars=max_heading_chars,
        font_size=heading_font_size, font_family=tokens.font_family,
        fill=tokens.accent, leading=heading_leading, bold=True,
    )

    for line in lines:
        cy = _add_wrapped_text_element(
            root, line,
            x=x, y=cy, max_chars=max_body_chars,
            font_size=body_font_size, font_family=tokens.font_family,
            fill=tokens.ink, leading=body_leading,
        )

    return cy


# ── recipe sections ──────────────────────────────────────────────────────────

def add_recipe_sections(
    root: Element,
    recipe: CocktailRecipe,
    plan: PosterLayoutPlan,
    tokens: StyleTokens,
) -> int:
    """Add ingredient + method lists. Returns garnish-insertion y."""
    frame = tokens.frame
    ml = _margin_left(frame)
    emphasis = plan.emphasis
    layout = plan.layout_variant

    ingredient_lines = [f"{item.amount}  {item.name}" for item in recipe.ingredients]
    method_lines = [f"{index}. {step}" for index, step in enumerate(recipe.steps, start=1)]

    avail_total = _content_width(frame)
    start_y = max(1230, _emphasis_list_start_y(emphasis))

    if layout == "stacked":
        cy = add_text_list(
            root, plan.ingredient_heading, ingredient_lines,
            x=ml, y=start_y, tokens=tokens,
        )
        cy = add_text_list(
            root, plan.method_heading, method_lines,
            x=ml, y=cy + 30, tokens=tokens,
        )
    else:
        col_gap = 80
        col_width = (avail_total - col_gap) // 2
        col2_x = ml + col_width + col_gap

        cy_left = add_text_list(
            root, plan.ingredient_heading, ingredient_lines,
            x=ml, y=start_y, tokens=tokens,
        )
        cy_right = add_text_list(
            root, plan.method_heading, method_lines,
            x=col2_x, y=start_y, tokens=tokens,
        )
        cy = max(cy_left, cy_right)

    return cy + 60


# ── garnish callout ───────────────────────────────────────────────────────────

def add_garnish_callout(
    root: Element,
    plan: PosterLayoutPlan,
    tokens: StyleTokens,
    y: int,
) -> None:
    """Add garnish text and optional visual garnish element."""
    if not plan.garnish_note or plan.garnish_style == "none":
        return

    frame = tokens.frame
    ml = _margin_left(frame)

    gs = plan.garnish_style
    group = SubElement(root, "g", {"id": "garnish-callout"})

    # Visual garnish icon (left of the text)
    icon_x = ml
    icon_y = y - 6
    _draw_garnish_icon(group, gs, icon_x, icon_y, tokens)

    # Garnish label to the right of the icon
    text_x = icon_x + 70
    available_w = POSTER_SIZE[0] - text_x - _margin_right(frame)
    max_chars = _max_chars_for_width(28, available_w, tokens.font_family)
    _add_wrapped_text_element(
        group, plan.garnish_note,
        x=text_x, y=y, max_chars=max_chars,
        font_size=28, font_family=tokens.font_family,
        fill=tokens.accent, leading=44,
    )


def _draw_garnish_icon(
    group: Element,
    garnish_style: str,
    cx: int,
    cy: int,
    tokens: StyleTokens,
) -> None:
    """Draw a small SVG garnish shape centered at (cx, cy)."""
    stroke = tokens.accent
    fill = tokens.accent + "40"  # accent at ~25% opacity

    if garnish_style == "citrus_wheel":
        SubElement(group, "circle", {
            "cx": str(cx), "cy": str(cy), "r": "22",
            "fill": fill, "stroke": stroke, "stroke-width": "3",
        })
        for angle in (0, 45, 90, 135):
            rad = angle * 3.14159 / 180
            dx = int(22 * (1 if angle < 90 else -1) * (0.7 if angle == 45 or angle == 135 else 1))
            dy = int(22 * (0 if angle == 0 or angle == 90 else (1 if angle < 90 else -1)))
            SubElement(group, "line", {
                "x1": str(cx), "y1": str(cy),
                "x2": str(cx + dx), "y2": str(cy - dy),
                "stroke": stroke, "stroke-width": "2",
            })
    elif garnish_style == "citrus_peel":
        SubElement(group, "path", {
            "d": f"M{cx-20} {cy+8} Q{cx-10} {cy-15} {cx+5} {cy-8} T{cx+20} {cy-10}",
            "fill": "none", "stroke": stroke, "stroke-width": "3",
            "stroke-linecap": "round",
        })
    elif garnish_style == "herb_sprig":
        SubElement(group, "line", {
            "x1": str(cx), "y1": str(cy + 20), "x2": str(cx), "y2": str(cy - 15),
            "stroke": stroke, "stroke-width": "2",
        })
        for lx, ly in ((cx - 8, cy - 8), (cx + 7, cy - 2), (cx - 6, cy + 8)):
            SubElement(group, "ellipse", {
                "cx": str(lx), "cy": str(ly),
                "rx": "7", "ry": "4",
                "fill": fill, "stroke": stroke, "stroke-width": "1.5",
                "transform": f"rotate({20 if lx < cx else -20}, {lx}, {ly})",
            })
    elif garnish_style == "berry":
        SubElement(group, "circle", {
            "cx": str(cx - 6), "cy": str(cy - 2), "r": "12",
            "fill": fill, "stroke": stroke, "stroke-width": "2",
        })
        SubElement(group, "circle", {
            "cx": str(cx + 8), "cy": str(cy + 5), "r": "10",
            "fill": fill, "stroke": stroke, "stroke-width": "2",
        })
        SubElement(group, "line", {
            "x1": str(cx), "y1": str(cy - 14),
            "x2": str(cx), "y2": str(cy - 24),
            "stroke": stroke, "stroke-width": "2",
        })
    else:
        pass  # "text" — no icon
