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

Customise layout and emphasis:

```bash
uv run cocktail-poster --recipe examples/margarita.json --style bauhaus --emphasis title-heavy --layout stacked --out poster.svg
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

Then use `--use-llm` from the CLI (falls back to deterministic planning on failure):

```bash
uv run cocktail-poster --recipe examples/margarita.json --style art_deco --use-llm --out poster.svg
```

Or `use_llm=True` from the Python API.

## Python API

```python
from cocktail_recipe_visualiser import make_poster, CocktailRecipe, Ingredient
from cocktail_recipe_visualiser.planner import plan_poster_fallback

recipe = CocktailRecipe(
    name="Negroni",
    glass="rocks",
    ingredients=[
        Ingredient(name="Gin", amount="30 ml"),
        Ingredient(name="Campari", amount="30 ml"),
        Ingredient(name="Sweet vermouth", amount="30 ml"),
    ],
    steps=["Stir with ice.", "Strain over a large cube.", "Express orange peel."],
    garnish="Orange peel",
)

# Deterministic (default)
svg = make_poster(recipe, style="bauhaus")

# LLM-powered planning
svg = make_poster(recipe, style="art_deco", use_llm=True)

# Custom layout via plan override
plan = plan_poster_fallback(recipe, "minimal")
plan.emphasis = "title-heavy"       # title-heavy | visual | balanced | minimalist
plan.layout_variant = "stacked"     # side-by-side | stacked
svg = make_poster(recipe, style="minimal", plan=plan)
```

### Emphasis presets

| `emphasis` | Title size | Feel |
|---|---|---|
| `title-heavy` | 110px | Big bold title, compact body |
| `visual` | 72px | Smaller title, larger glass presence |
| `balanced` | 92px | Default: even proportions |
| `minimalist` | 64px | Airy whitespace, restrained |

### Layout variants

| `layout_variant` | |
|---|---|
| `side-by-side` | Ingredients left, method right (default) |
| `stacked` | Ingredients top, method bottom |

### Garnish visuals

The planner auto-detects garnish types from the recipe text:
- `citrus_wheel` — Lime wheel, orange wheel, etc.
- `citrus_peel` — Orange peel, lemon twist, etc.
- `herb_sprig` — Mint sprig, basil leaves, etc.
- `berry` — Cherry, olive, etc.

A visual garnish icon is drawn next to the garnish text.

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

The LLM/PydanticAI layer produces typed `PosterLayoutPlan` data — choosing emphasis, layout variant, creative headings, and garnish style. The deterministic fallback planner works without API keys. Python owns SVG construction through reusable components that interpret plan fields into visual choices (title scale, column layout, garnish icons).
