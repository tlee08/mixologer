from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    pass
else:
    _env = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(_env)

from .api import make_poster, make_poster_from_file
from .models import CocktailRecipe, Ingredient, PosterLayoutPlan

__all__ = [
    "CocktailRecipe",
    "Ingredient",
    "PosterLayoutPlan",
    "make_poster",
    "make_poster_from_file",
]
