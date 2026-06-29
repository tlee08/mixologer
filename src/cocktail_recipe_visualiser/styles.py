from __future__ import annotations

from .models import PosterStyleName, StyleTokens


SUPPORTED_STYLES: dict[str, StyleTokens] = {
    "bauhaus": StyleTokens(
        name=PosterStyleName.BAUHAUS,
        background="#f7f1df",
        ink="#1f1f1f",
        accent="#d7332f",
        secondary="#f0b400",
        muted="#0067a8",
        font_family="Futura, Avenir, Helvetica, Arial, sans-serif",
        frame="asymmetric",
    ),
    "art_deco": StyleTokens(
        name=PosterStyleName.ART_DECO,
        background="#111111",
        ink="#f8efd2",
        accent="#d6a84f",
        secondary="#6f1d1b",
        muted="#2d5d73",
        font_family="Copperplate, Georgia, serif",
        frame="ornate",
    ),
    "minimal": StyleTokens(
        name=PosterStyleName.MINIMAL,
        background="#fbfaf6",
        ink="#202020",
        accent="#8a8a8a",
        secondary="#d8d2c4",
        muted="#efeee9",
        font_family="Helvetica Neue, Helvetica, Arial, sans-serif",
        frame="quiet",
    ),
    "blueprint": StyleTokens(
        name=PosterStyleName.BLUEPRINT,
        background="#123a63",
        ink="#e9fbff",
        accent="#61d6ff",
        secondary="#9be7ff",
        muted="#2d5f8c",
        font_family="Menlo, Consolas, monospace",
        frame="technical",
    ),
}


def get_style(style: str | PosterStyleName) -> StyleTokens:
    key = str(style)
    if key.startswith("PosterStyleName."):
        key = style.value  # type: ignore[union-attr]
    try:
        return SUPPORTED_STYLES[key]
    except KeyError as exc:
        supported = ", ".join(SUPPORTED_STYLES)
        raise ValueError(f"Unsupported style '{style}'. Choose one of: {supported}.") from exc
