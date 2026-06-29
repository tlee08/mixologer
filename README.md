# Cocktail Recipe Visualiser

Generate SVG cocktail recipe posters from a typed recipe and a named poster style.

This package is being rebuilt as an SVG-first poster maker. The old raster prototype remains in the repo only as historical reference.

## Quick Start

Install/sync with uv:

```bash
uv sync
```

Generate a poster:

```bash
uv run cocktail-poster --recipe examples/margarita.json --style bauhaus --out poster.svg
```

Supported styles:

- `bauhaus`
- `art_deco`
- `minimal`
- `blueprint`

## Python API

```python
from cocktail_recipe_visualiser.api import make_poster_from_file

svg = make_poster_from_file("examples/margarita.json", style="minimal")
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
