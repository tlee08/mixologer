from __future__ import annotations

from enum import StrEnum
import json
from pathlib import Path

try:
    from pydantic import BaseModel, Field
except ModuleNotFoundError:  # pragma: no cover - offline bootstrap fallback
    from dataclasses import dataclass

    def Field(*, min_length: int | None = None):
        return None

    class BaseModel:
        def __init__(self, **kwargs):
            annotations = getattr(self, "__annotations__", {})
            for name in annotations:
                if name in kwargs:
                    setattr(self, name, kwargs[name])
                elif hasattr(self.__class__, name):
                    setattr(self, name, getattr(self.__class__, name))

        @classmethod
        def model_validate(cls, data):
            annotations = getattr(cls, "__annotations__", {})
            values = dict(data)
            if cls.__name__ == "CocktailRecipe":
                values["ingredients"] = [
                    item if isinstance(item, Ingredient) else Ingredient(**item)
                    for item in values.get("ingredients", [])
                ]
            if cls.__name__ == "StyleTokens" and isinstance(values.get("name"), str):
                values["name"] = PosterStyleName(values["name"])
            if cls.__name__ == "PosterLayoutPlan" and isinstance(values.get("style"), str):
                values["style"] = PosterStyleName(values["style"])
            return cls(**{name: values[name] for name in annotations if name in values})

        @classmethod
        def model_validate_json(cls, raw):
            return cls.model_validate(json.loads(raw))


class PosterStyleName(StrEnum):
    BAUHAUS = "bauhaus"
    ART_DECO = "art_deco"
    MINIMAL = "minimal"
    BLUEPRINT = "blueprint"


class Ingredient(BaseModel):
    name: str
    amount: str


class CocktailRecipe(BaseModel):
    name: str
    glass: str = "coupe"
    ingredients: list[Ingredient] = Field(min_length=1)
    steps: list[str] = Field(min_length=1)
    garnish: str | None = None

    @classmethod
    def from_json_file(cls, path: str | Path) -> CocktailRecipe:
        return cls.model_validate_json(Path(path).read_text(encoding="utf-8"))


class StyleTokens(BaseModel):
    name: PosterStyleName
    background: str
    ink: str
    accent: str
    secondary: str
    muted: str
    font_family: str
    frame: str


class PosterLayoutPlan(BaseModel):
    title: str
    subtitle: str
    style: PosterStyleName
    hero_shape: str
    ingredient_heading: str = "Ingredients"
    method_heading: str = "Method"
    garnish_note: str | None = None
    emphasis: str = "balanced"
    layout_variant: str = "side-by-side"
    garnish_style: str = "text"
