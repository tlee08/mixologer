# Verification Playbook

Before claiming completion:

1. Run `uv run pytest`.
2. Generate at least one poster with the CLI.
3. Parse the generated SVG as XML.
4. Check `git status --short`.
5. Summarize any uncommitted files and why they remain.

Use exact commands in status reports. Do not claim tests pass unless the latest run passed.
