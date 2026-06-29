# Cocktail Recipe Visualiser

Generate SVG cocktail recipe posters from a typed recipe and a named poster style.

## Quick Start

Install/sync with uv:

```bash
uv sync
```

Generate a poster:

```bash
uv run cocktail-poster --recipe examples/margarita.json --style bauhaus --out poster.svg
uv run cocktail-poster --recipe examples/negroni.json --style art_deco --out negroni.svg
```

Override the display name:

```bash
uv run cocktail-poster --recipe examples/margarita.json --style art_deco --cocktail "Summer Margarita" --out poster.svg
```

Supported styles:

- `bauhaus`
- `art_deco`
- `minimal`
- `blueprint`

### LLM Planning (optional)

PydanticAI can optionally enhance layout planning via DeepSeek. Set your API key:

```bash
export DEEPSEEK_API_KEY="sk-..."
```

Or create a `.env` file in the project root (loaded automatically).

Then use `use_llm=True` in the API. Falls back to deterministic planning if the LLM is unavailable.

## Python API

```python
from cocktail_recipe_visualiser import make_poster_from_file, CocktailRecipe, Ingredient

# From a recipe file
svg = make_poster_from_file("examples/margarita.json", style="minimal")

# From a typed recipe (with optional LLM planning)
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

svg = make_poster(recipe, style="bauhaus")
svg = make_poster(recipe, style="art_deco", use_llm=True)  # PydanticAI planning
svg = make_poster(recipe, style="minimal", title_override="Summer Negroni")  # custom title
```

## Development

Read `AGENTS.md` before editing.

Run tests:

```bash
uv run pytest
```

If the sandbox blocks uv's default cache, use a repo-local cache:

```bash
UV_CACHE_DIR=.uv-cache uv run pytest
```

## Architecture

The LLM/PydanticAI layer is responsible for typed layout planning and art direction. Python owns deterministic SVG construction through reusable components.
