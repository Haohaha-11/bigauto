# README figures

The three figures follow the `ba-figure` workflow: decide what the reader should see, pick references from the gallery, borrow only how they present things, then draw. The sources are vector code in `docs/assets/src/`. Rebuild with `bash docs/assets/src/render.sh`.

| Figure | What the reader should see | Reference (gallery ID) | What it borrows |
|---|---|---|---|
| `hero.png` | The agent writes files, the red pen is the human, and the pilot curve ends up as Figure 1 of the paper | ARIES (`acl2024-2024.acl-long.377`) | Real document content with marks placed on the lines they refer to |
| `expand.png` | The same 8 experiments give 1 finding when they re-certify and 4 when they expand | AutoDiscovery (`neurips2025-1876`) | Two searches compared under one budget, with small charts as nodes |
| `pipeline.png` | A project is a trail of files, writing runs alongside the main experiments, and the human decides nine times | LLM and Simulation as Bilevel Optimizers (`icml2024-0582`) | Thin black frames, each file showing its own kind of content |

Conventions:

- Red is reserved for human decisions, blue for data.
- The topic, curves and findings in the figures are illustrative, not experimental results.
- The canvas is 1400 px wide and the smallest text is 15 px. Text is Times New Roman, file names Menlo, handwriting Bradley Hand.

`python tools/gallery.py fetch <id>` downloads a reference. Reference images belong to their authors and are not stored in this repository.
