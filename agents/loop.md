# Cocktail Poster Agent Loop

Use this loop whenever developing the cocktail poster maker package.

## Mission

Build a polished local tool that accepts a cocktail name, recipe, and poster style, then produces a valid infinitely zoomable SVG poster. The package should feel like a principal engineer's passion project: small, clear, well-factored, tested, and pleasant to extend.

## Operating Loop

1. Orient
   - Read `AGENTS.md`.
   - Read this file.
   - Inspect `pyproject.toml`, `src/cocktail_recipe_visualiser`, and `tests`.
   - Read the relevant playbooks in `agents/skills/`.

2. Pick the next thin vertical slice
   - Prefer slices that produce working software.
   - Keep each slice small enough to test and commit.
   - Do not preserve raster rendering paths unless explicitly asked.

3. Test first
   - Write the failing test for the next behavior.
   - Run the narrow test with `uv run pytest <path>::<test> -v`.
   - Confirm the failure proves the missing behavior.

4. Implement
   - Use deterministic Python components for SVG.
   - Let PydanticAI produce typed layout data, not raw full SVG.
   - Keep modules focused and names boring.

5. Verify
   - Run the narrow test.
   - Run `uv run pytest`.
   - Validate generated SVG structurally with XML parsing in tests.
   - Manually inspect output when layout or style changes materially.

6. Document
   - Update README examples and CLI usage when behavior changes.
   - Keep example recipe files current.

7. Commit
   - Check `git status --short`.
   - Stage only relevant files.
   - Commit coherent slices with `git commit -m "<msg>"`.

## Definition Of Done

The first polished milestone is complete when:

- Python API can generate an SVG poster.
- CLI can generate an SVG poster.
- PydanticAI-backed typed layout planning exists.
- `bauhaus`, `art_deco`, `minimal`, and `blueprint` styles are supported.
- SVG output is built from reusable components.
- Tests cover parsing, planning fallback, SVG validity, styles, and CLI output.
- README shows installation and usage.
- `uv run pytest` passes.
- Changes are committed in coherent slices when git is available.

## Local Playbooks

- `agents/skills/architecture.md`
- `agents/skills/pydanticai.md`
- `agents/skills/svg-components.md`
- `agents/skills/poster-styles.md`
- `agents/skills/testing.md`
- `agents/skills/verification.md`
