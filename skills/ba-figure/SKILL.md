---
name: ba-figure
description: "BigAuto 非数据图（头图、主图/架构图、其它示意图）：先从顶会参考图里定风格，再用 Codex image gen 直接生图，最后矢量化成 PDF 和可编辑 PPT。Use when the user says 头图、主图、架构图、流程图、方法图、Figure 1、teaser、示意图、画图美化."
---

# ba-figure：非数据图

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「图表呈现」：非数据图分头图、主图、其它图；AI 制图风格很差。设想的流程是 image gen 先生成非矢量图，再交给人类用某些 skill 处理成发表级别的图：

1. 从参考范围的文章里找风格（定几种风格），再选出合适的风格。
2. 借助 codex 的 image gen 直接生成非矢量图。
3. 由 Claude 或 GPT 矢量化，转成 PDF 和 PPT。

待定：怎么挑选合适的风格？审美从哪里来？（下面第 1 步给出当前做法：用顶会参考图 + 锚点评审代替"凭感觉"。）

## 每张图先说明存在的意义

在 `Writing/FIGURE_PLAN.md` 里每张图一行：图名、类别（头图 / 主图 / 其它）、对应的 claim 或 finding、读者 10 秒内应看出什么。对应不上 claim 的图不进正文。

## 步骤

1. **定风格（参考范围）**
   - 选 pattern：头图 → `teaser` / `conceptual`；主图 → `architecture` / `pipeline` / `framework`；分类综述 → `taxonomy`。
   - `python tools/gallery.py search "<关键词>" --pattern <p> --min-year 2024` 从 3,449 张顶会 Figure 1 里找 8–12 张；`tools/gallery.py fetch <id>...` 下载到 `Writing/figures/<name>/refs/`。优先 Oral / Spotlight / Best 角标的图。
   - 把候选参考归纳成 2–3 种风格（布局、配色、元素密度、字体），写进 `Writing/figures/<name>/STYLE.md`。PaperBanana 的 `third_party/paperbanana/style_guides/neurips2025_diagram_style_guide.md` 是一份现成的风格总结，可直接对照。
   - 选风格交给评审而不是执行者：在全新上下文里给评审者看参考图和风格描述，按 `third_party/aris/skills/shared-references/taste-calibration.md` 的做法打分；最后**人选定风格**。
2. **生图（非矢量）**
   - Codex 本机 image gen：`aris:paper-illustration-image2`（经 Codex app-server 调原生生图），或 `third_party/handoff-skills/paperbanana`（PaperBanana 的 Retriever / Planner / Stylist / Visualizer / Critic 方法，改用 Codex image_gen，不需要 API key）。批量出图可运行 `bash tools/imagegen_batch.sh Writing/figures/<name> [...]`。每个目录的 `prompt.txt` 要求保存 `candidate-1.png` 至 `candidate-3.png`。脚本从 PATH 或 `CODEX_BIN` 找本机 Codex。公共前缀在 `prompts/imagegen_common.txt`，模板在 `prompts/hero_figure.md`。
   - prompt 里写明：文字白名单（逐字）、模块和箭头列表、所选风格的要点、**只画点名的元素，禁止填充装饰图标**（v1 经验：列图标词汇表会让它往图里塞无关图标）。
   - 每张 2–3 个候选；逐张核对文字拼写、模块数、箭头指向（v1 出过箭头指错的情况），不合格的重生或局部修。
3. **矢量化（PDF 与 PPT）**
   - 可编辑重建：`ccfa:ccf-visual-composer` 的 editable-reconstruction 模式（`references/architecture-diagram-generation.md`、`references/editable-pptx.md`），或 `third_party/handoff-skills/draw-in-method`（输出原生 PPTX / Draw.io）；PPTX 细节用 `third_party/anthropic-skills/skills/pptx`。
   - 结构简单的流程图也可以用 `aris:figure-spec`（JSON → SVG → PDF）直接出矢量。
   - 最终交付：`<name>.pdf`（入稿）、`<name>.pptx`（可编辑）、原始生图 PNG（留档）。
4. **QA**：编译后 `python tools/fig_qa.py Writing/paper/main.pdf --out Writing/figures/_qa --check --expect-figures <正文图数>` 检查图内最小字号、图幅、裁切。全文图片使用同一栏宽时加 `--width-mm <实测栏宽>`。检查报告 `notes` 中需目视确认的图内文字，再通读 PDF 确认风格一致。

## 过门

- FIGURE_PLAN.md 里每张图都对应 claim 或 finding；
- 风格由人选定，`STYLE.md` 写明参考图 id；
- 文字与白名单逐字一致、箭头语义正确；
- 有 PDF 和可编辑 PPTX；fig_qa 通过（正文图字号 ≥8pt、宽度等于栏宽）。
