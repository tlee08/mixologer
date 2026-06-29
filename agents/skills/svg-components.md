# SVG Components Playbook

SVG rendering must be reusable and deterministic.

Use Python SVG libraries where practical. Components should return SVG groups or drawing primitives, not raw page strings, unless they are the final composition boundary.

Component candidates:

- Background
- Title block
- Ingredient list
- Method steps
- Glass silhouette
- Measure bars
- Garnish callout
- Decorative style frame

Validation rules:

- Output must parse as XML.
- Root element must be `<svg>`.
- Include `viewBox`.
- Avoid raster images.
- Avoid script tags and event handler attributes.
- Prefer text and vector paths/shapes.
