---
name: ba-figure
description: "BigAuto 非数据图：用选定的参考图直接指导 Codex 生图，复核研究含义与风格，再交付 PDF 和可编辑源件。Use when the user says 头图、主图、架构图、流程图、方法图、Figure 1、teaser、示意图、画图美化."
---

# ba-figure：非数据图

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「图表呈现」：非数据图分头图、主图、其它图；AI 制图风格很差。设想的流程是 image gen 先生成非矢量图，再交给人类用某些 skill 处理成发表级别的图：

1. 从参考范围的文章里找风格（定几种风格），再选出合适的风格。
2. 借助 codex 的 image gen 直接生成非矢量图。
3. 由 Claude 或 GPT 矢量化，转成 PDF 和 PPT。

## 每张图先说明存在的意义

在 `Writing/FIGURE_PLAN.md` 里每张图一行：图名、类别（头图 / 主图 / 其它）、对应的 claim 或 finding、读者 10 秒内应看出什么。对应不上 claim 的图不进正文。

## 步骤

1. **定风格（参考范围）**
   - 用户已经指了参考图时，直接采用。否则用 `python tools/gallery.py search "<关键词>" --pattern <p> --min-year 2024` 找与当前图用途相近的候选。头图可查 `teaser` / `conceptual`，方法图可查 `architecture` / `pipeline`。用 `python tools/gallery.py fetch <id>...` 取图，比较后由用户选定风格。需要独立比较时，见 `third_party/aris/skills/shared-references/taste-calibration.md`。
   - 在 `Writing/figures/<name>/STYLE.md` 记下选中的参考图和具体借鉴点，例如“同构分面让两例可比，彩框和放大窗直接标出证据”。参考里的论文内容和结果不移植到当前研究。
2. **把参考图送进生图**
   - 用当前会话的 Codex 原生生图，将选定的图片文件作为实际视觉输入。Claude 可经 `aris:paper-illustration-image2` 调本机 Codex，确认生成会话确实读到了图。若后端只能收文字或图片未读到，换能传图的入口，或明确标注所得仅为文字草稿。文件名、链接和风格笔记是溯源材料。
   - 用 `prompts/hero_figure.md` 写短 prompt，交代读者要理解的问题、案例和科研上必须准确的关系。保留关键名称、因果顺序、数据出处等必要约束，构图、分面、配色、插图与批注按参考和内容发挥。首版先判断方向，确有必要再比较多个候选。
   - 需要批量出图时，给每个图目录准备 `prompt.txt`，用 `bash tools/imagegen_batch.sh --reference <图片文件> Writing/figures/<name> [...]` 把图片附给本机 Codex。可重复传 `--reference`。批量任务的输出约定见 `prompts/imagegen_common.txt`。
   - 成图与参考并排看，指出参考的哪些表达方式在成图里起了作用。再核对图中文字、事件、箭头和证据语义。已有图风格对路时，优先定点修错，保留画面结构。
3. **矢量化（PDF 与 PPT）**
   - 可编辑重建：`ccfa:ccf-visual-composer` 的 editable-reconstruction 模式（`references/architecture-diagram-generation.md`、`references/editable-pptx.md`），或 `third_party/handoff-skills/draw-in-method`（输出原生 PPTX / Draw.io）；PPTX 细节用 `third_party/anthropic-skills/skills/pptx`。
   - 重建时保留通过复核的分面、证据标记和批注关系。视频帧等素材可以嵌入，文字和连线保持可编辑。
   - 结构简单的流程图也可以用 `aris:figure-spec`（JSON → SVG → PDF）直接出矢量。
   - 最终交付：`<name>.pdf`（入稿）、`<name>.pptx`（可编辑）、原始生图 PNG（留档）。
4. **QA**：编译后 `python tools/fig_qa.py Writing/paper/main.pdf --out Writing/figures/_qa --check --expect-figures <正文图数>` 检查图内最小字号、图幅、裁切。全文图片使用同一栏宽时加 `--width-mm <实测栏宽>`。检查报告 `notes` 中需目视确认的图内文字，再通读 PDF 确认风格一致。

## 过门

- FIGURE_PLAN.md 里每张图都对应 claim 或 finding；
- 已用选定参考作为视觉输入，`STYLE.md` 记录借鉴点；成图并排复核时能看出这些设计如何帮助阅读；
- 需要逐字或精确符号的标签与原文一致；事件次序、箭头和证据关系正确；
- 有 PDF 和可编辑 PPTX；fig_qa 通过（正文图字号 ≥8pt、宽度等于栏宽）。
