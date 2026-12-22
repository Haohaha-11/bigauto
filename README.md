<h1 align="center">BigAuto</h1>

<p align="center"><b>The agent does the research step by step. You make the calls that change its direction.</b></p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#how-a-project-runs">Workflow</a> ·
  <a href="#expand-dont-re-certify">Expand</a> ·
  <a href="#stages-and-files">Stages</a> ·
  <a href="#tools">Tools</a> ·
  <a href="#upstream">Upstream</a>
</p>

<p align="center">
  <img src="docs/assets/hero.png" alt="Four pages in a row: a topic board, a pilot, a findings file and a paper. A red pen ticks two topics, circles the point where the pilot curves split, and sends finding F1 to the main text. The pilot curve becomes Figure 1 of the paper." width="100%">
</p>

BigAuto is a set of research skills for Claude Code that covers a project from choosing a topic to submitting the paper. Each stage has a fixed file to write and conditions to meet before the next one starts. When a decision would change the direction of the work, BigAuto stops, lays out the options, its recommendation and the evidence, and waits for you.

Open-source skills can already check novelty, run experiments, write papers and draw figures. BigAuto calls them directly and adds three things of its own:

- **Files.** Every stage leaves a file in a fixed format, and the next stage reads only those files. If the session drops, the model changes or someone else takes over, work resumes from disk.
- **Gates.** A pilot starts only after its rejection criteria are written down. A main experiment starts only after you can say which sentence it would add to the paper.
- **Decisions.** Nine choices, such as the topic, the go-ahead after the pilot and the storyline, are yours. Each one is recorded in `bigauto.yaml`.

## Quick start

You need Claude Code, Python 3.10 or later, and a logged-in Codex CLI for cross-model review. Figures can be drawn by Claude, Codex or Gemini, whichever you have. Compiling papers also needs LaTeX.

```bash
git clone https://github.com/Haohaha-11/bigauto ~/bigauto

# Install into your research project and create Research / Experiment / Writing
bash ~/bigauto/tools/install.sh ~/research/my-project --init

# Register the cross-model reviewer once (writes to your user-level Claude Code config)
claude mcp add codex -s user -- python3 "$HOME/bigauto/third_party/aris/mcp-servers/codex-exec/server.py"

cd ~/research/my-project && claude
```

Then tell it what you want:

```text
Start a new project with bigauto. Direction: retrieval augmentation for long-video understanding.
Target: NeurIPS 2027. Compute: 8×H100 for two weeks.
```

Skills are symlinked into the project's own `.claude/skills/`. Add `--dry-run` to see the install plan first. Windows and other options are covered in the [install guide](docs/install.md). The skills and the documents under `docs/` are written in Chinese.

## How a project runs

<p align="center">
  <img src="docs/assets/pipeline.png" alt="Files in the Research, Experiment and Writing folders linked in order. After the pilot, the main experiments and the writing start together. Red pen marks the nine human decisions: pick, keep 2, approve, go, tests OK, main text, this story, this style and roll back." width="100%">
</p>

**Research.** BigAuto maps the field with its paper pool. Two models propose topics independently, and a third ranks them and argues against the best ones. You pick the ones worth pursuing. BigAuto then checks novelty, reads closely, narrows the list to two or three and writes a proposal.

**Experiment.** The pilot states its expected result and rejection criteria first, and they stay frozen once committed. When the results are in, you decide whether the topic goes ahead. The main experiments expand from there and are distilled into findings, each with a one-sentence claim, its evidence and its scope. Finally BigAuto simulates the strongest possible rejection and answers it point by point, with a new experiment or a revision.

**Writing.** Writing starts as soon as the pilot passes and runs alongside the main experiments. Before drafting, BigAuto studies how similar papers tell their story, compares their traits with yours, and proposes two or three directions for you to choose from. The storyline comes first, and every figure and table maps to a finding.

If a result overturns an earlier conclusion, the [rollback table](skills/bigauto/references/rollback.md) says which stage to return to. Nothing moves until you confirm, and the replaced files are kept in `_superseded/`.

## Expand, don't re-certify

<p align="center">
  <img src="docs/assets/expand.png" alt="Two ways to spend 8 experiments. On the left, new seeds, resampling and t-tests repeat the same bar chart and give 1 finding. On the right, the pilot branches into breadth, mechanism, trend and boundary, and consequence, and gives 4 findings." width="100%">
</p>

Left to run the main experiments alone, an AI tends to certify the same number again and again, because rerunning takes no judgment and designing a new experiment does. BigAuto asks one question before each experiment starts:

> **If the result is X, which sentence or figure does the paper gain?**

If the only answer is "the result is stable", the experiment stays out of the main set. Multiple seeds, error bars and fair baselines are expected by default and do not count as experiments. Experiments that defend against criticism wait for the supporting stage, where each one answers a specific reviewer objection.

## Stages and files

| Stage | Skill | File it leaves | You decide |
|---|---|---|---|
| Topic | [`ba-topic`](skills/ba-topic/SKILL.md) | `Research/topic-board.md` | which candidates to pursue |
| Survey | [`ba-survey`](skills/ba-survey/SKILL.md) | `Research/research-wiki/` | |
| Converge | [`ba-converge`](skills/ba-converge/SKILL.md) | `Research/convergence.md` | which two or three to keep |
| Deep read | [`ba-deepread`](skills/ba-deepread/SKILL.md) | `Research/deepread.md`, `proposal.md` | whether to approve the proposal |
| Pilot | [`ba-pilot`](skills/ba-pilot/SKILL.md) | `Experiment/pilot/<id>/PILOT.md` | go ahead or adjust |
| Main experiments | [`ba-main-exp`](skills/ba-main-exp/SKILL.md) | `Experiment/main/<exp>/EXP_CARD.md` | whether to run statistical tests |
| Findings | [`ba-findings`](skills/ba-findings/SKILL.md) | `Experiment/FINDINGS.md` | which go in the main text |
| Supporting experiments | [`ba-support-exp`](skills/ba-support-exp/SKILL.md) | `Experiment/support/REBUTTAL_MATRIX.md` | |
| Format | [`ba-format`](skills/ba-format/SKILL.md) | `Writing/paper/VENUE.md` | |
| Writing | [`ba-writing`](skills/ba-writing/SKILL.md) | `Writing/STORYLINE.md`, `Writing/paper/` | the storyline |
| Diagrams | [`ba-figure`](skills/ba-figure/SKILL.md) | `Writing/figures/<name>/` | the style |
| Plots | [`ba-plot`](skills/ba-plot/SKILL.md) | `Writing/figures/<name>/` | |
| Tables | [`ba-table`](skills/ba-table/SKILL.md) | `Writing/tables/` | |
| Demo video (optional) | [`ba-video`](skills/ba-video/SKILL.md) | `Writing/video/<name>/` | the audience and references, footage, script and sample |

The orchestrator, [`bigauto`](skills/bigauto/SKILL.md), tracks where the project stands and handles the ninth decision, rolling back. [`ba-robust`](skills/ba-robust/SKILL.md) covers resuming long jobs, remote machines and session handoff. The [stage map](skills/bigauto/references/stage-map.md) lists the upstream skills each stage calls and the conditions for passing it.

## Figures

Diagrams never start from a blank page. `ba-figure` first asks what the reader should see, then looks for references among 3,449 Figure 1s from top venues, compares how they make their point, and proposes two or three directions. You choose one. It then draws the figure, checks every label, and delivers a PDF and an editable PPTX. `ba-plot` draws data plots in matplotlib, following the style of a reference figure.

The three figures on this page also started from gallery references. The [figure notes](docs/assets/STYLE.md) say what each one borrows. Their topic and curves are illustrative.

## Demo video

`ba-video` is an optional stage for launch films and demo videos, and it also works without a paper project. It goes in five steps: audience and goal, reference films, footage, message and script, then a short sample before frame-by-frame edits. The full film is rendered only after you approve the script. The rules come from [making two launch films](skills/ba-video/references/retro.md). Its sign-offs are separate from the nine decisions above.

## Tools

These scripts also work on their own. Run them from the repository root.

| Command | What it does |
|---|---|
| `python tools/paper_pool.py stats "<query>"` | Paper counts and acceptance status by year for a topic, from 90,820 papers at ten major venues |
| `python tools/paper_pool.py search "<query>" --venue iclr,icml,neurips` | Finds papers by venue, year and status |
| `python tools/gallery.py search "<query>" --pattern pipeline` | Finds reference Figure 1s; `fetch <id>` downloads them |
| `python tools/fig_qa.py paper.pdf --out qa/` | Checks minimum font size, figure width and cropping |
| `python tools/prose_compare.py compare refs/ --ours draft.txt` | Compares a passage with the same passage in similar papers; `fetch <arXiv ID>` downloads abstracts |
| `python tools/prose_scan.py main.tex` | Flags banned words and defensive phrasing |

The paper pool covers 2023 to 2026 and is built from Paper Copilot data. See the [pool notes](data/pool/README.md) for coverage by venue and year.

## Upstream

BigAuto is built on the projects below. Versions are pinned in [`LOCK.json`](third_party/LOCK.json), and [landscape.md](docs/landscape.md) explains why each was chosen.

| Used for | Projects |
|---|---|
| Novelty checks, wiki, running experiments, audits | [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) |
| Storyline, writing, venue templates | [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills), [Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) |
| Avoiding over-defense | [HERO](https://github.com/wanshuiyin/HERO-Anti-OverDefense), [anti-defensive-writing](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill) |
| Diagrams | [PaperBanana](https://github.com/dwzhu-pku/PaperBanana), [topconf-paper-figure-gallery](https://github.com/qwdwqfwq/topconf-paper-figure-gallery), [draw-in-method](https://github.com/Haohaha-11/draw-in-method) |
| Plots | [FigMirror](https://github.com/VILA-Lab/FigMirror), [SciencePlots](https://github.com/garrettj403/SciencePlots) |
| Paper data | [Paper Copilot](https://github.com/papercopilot/paperlists), [papers.cool](https://papers.cool) |
| PPTX and PDF | [anthropics/skills](https://github.com/anthropics/skills) |
| Partial references | [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills), [Orchestra](https://github.com/Orchestra-Research/AI-Research-SKILLs), [AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2), [uditgoenka/autoresearch](https://github.com/uditgoenka/autoresearch), [karpathy/autoresearch](https://github.com/karpathy/autoresearch), [claim2evidence](https://github.com/Gatsby0916/claim2evidence-skill), [scholar-forge](https://github.com/hyl-ailab/scholar-forge), [Awesome-AI4Research](https://github.com/LightChen233/Awesome-AI4Research) |

## Status

Installation, the paper pool, experiment resume and figure checks have each been tested end to end, with 90 regression tests. The [test report](docs/testing/2026-11-28/README.md) has the details. Next up are a full run on a real topic, from choosing it to submission, and Codex support in the installer.

## Contributing

BigAuto's own logic lives in `skills/`. Requirements are in [`docs/problems.md`](docs/problems.md), and every rule should trace back to them. `third_party/` holds upstream snapshots: refresh them with `python tools/vendor.py --only <name>` instead of editing them. Run `python tools/check_refs.py` after any change. Conventions for agents are in [AGENTS.md](AGENTS.md).

Content under `third_party/` belongs to its original authors. See each directory's `UPSTREAM.md` for its license.
