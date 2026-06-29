# Agent Instructions

This project is a Codex-first, tool-neutral Python package for generating SVG cocktail recipe posters.

Before editing code, read:

1. `agents/loop.md`
2. The relevant files in `agents/skills/`

Use `uv` for all Python workflows.

Common commands:

```bash
uv sync
uv run pytest
uv run cocktail-poster --cocktail "Margarita" --recipe examples/margarita.json --style bauhaus --out poster.svg
git status --short
git add <files>
git commit -m "<msg>"
```

Core constraints:

- Build from scratch inside the `src/cocktail_recipe_visualiser` package.
- Treat old raster/OpenCV/PIL code as historical reference only.
- The poster image output must be SVG.
- Use reusable Python SVG components to keep LLM prompts short and rendering deterministic.
- Use PydanticAI for typed cocktail/style/layout planning.
- First supported poster styles are `bauhaus`, `art_deco`, `minimal`, and `blueprint`.
- Prefer a clean Python API first, with a CLI front door.
- Run tests before claiming work is complete.

Agent constraints:

- Use context7 to get the most up-to-date package APIs
- Use tavily for internet querying
- ALWAYS use karpathy guidelines skill
- ALWAYS speak in caveman (use caveman skill)
