# PydanticAI Playbook

Use PydanticAI for typed planning and art direction.

The agent may:

- Normalize recipe text into structured data.
- Select style tokens from a supported style.
- Choose high-level layout emphasis such as title scale, panel order, and garnish callout.

The agent must not:

- Generate the full SVG.
- Emit arbitrary unvalidated SVG fragments.
- Choose unsupported styles.
- Bypass Pydantic models.

The deterministic fallback planner must work without network access or API keys so tests and local development stay reliable.

Expected shape:

```python
from pydantic_ai import Agent

agent = Agent(
    model="openai:gpt-4o",
    output_type=PosterLayoutPlan,
    instructions="Return typed layout data for a cocktail poster.",
)
```

If the installed PydanticAI API changes, update this playbook and keep the package wrapper narrow.
