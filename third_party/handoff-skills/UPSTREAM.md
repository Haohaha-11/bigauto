# handoff-skills

- Source: four-papers handoff package on haojiang-windows, `E:\research_handoff\four_papers_20261104_130602\skills\` (not on GitHub)
- Snapshot date: 2026-11-11
- Role in BigAuto: **adopt** (`paperbanana`, `draw-in-method`), **reference** (`clarify-first`, `requirement-coverage`)
- What BigAuto uses:
  - `paperbanana/`: PaperBanana's Retriever / Planner / Stylist / Visualizer / Critic method driven by Codex built-in image_gen (no OpenRouter / Gemini key), data plots stay in local matplotlib.
  - `draw-in-method/` (upstream https://github.com/Haohaha-11/draw-in-method, commit `d027d2d5`, 2026-08-25): replicate a figure as native editable PPTX or Draw.io (semantic-first analysis, typed connectors), used for the vectorization step of ba-figure.
  - `clarify-first/`, `requirement-coverage/`: request-clarification and requirement-coverage checks used by the ccfa handoff workflow.

Do not edit files here; BigAuto adaptations live in `skills/`.
