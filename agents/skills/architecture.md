# Architecture Playbook

The package is built from scratch in `src/cocktail_recipe_visualiser`.

Prefer these boundaries:

- `models.py`: Pydantic domain models for cocktails, recipes, ingredients, styles, and layout plans.
- `styles.py`: the style registry for `bauhaus`, `art_deco`, `minimal`, and `blueprint`.
- `components.py`: reusable SVG component functions.
- `planner.py`: deterministic fallback planner plus PydanticAI agent wrapper.
- `renderer.py`: composition from typed layout data to SVG.
- `api.py`: public Python API.
- `cli.py`: command line interface.

Rules:

- Keep rendering deterministic.
- Keep LLM-facing data small and typed.
- Do not let generated text own geometry that should be calculated.
- Prefer immutable-ish Pydantic models for contracts.
- Split by responsibility, not by framework layer.
