# Testing Playbook

Use test-first development for behavior changes.

Run narrow tests first:

```bash
uv run pytest tests/test_api.py::test_make_poster_returns_valid_svg -v
```

Then run the suite:

```bash
uv run pytest
```

Test these behaviors:

- Recipe JSON parses into typed models.
- Each supported style exists.
- API returns valid SVG.
- CLI writes an SVG file.
- Generated SVG contains no raster image tags or scripts.
- Fallback planner works without calling an LLM.
