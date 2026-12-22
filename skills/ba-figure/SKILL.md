---
name: ba-figure
description: "BigAuto 非数据图：用选定的参考图直接指导出图，画手可以是 Codex、Gemini 或 Claude，复核研究含义与风格，再交付 PDF 和可编辑源件。Use when the user says 头图、主图、架构图、流程图、方法图、Figure 1、teaser、示意图、画图美化."
---

# ba-figure：非数据图

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「图表呈现」：非数据图分头图、主图、其它图；AI 制图风格很差。设想的流程是 image gen 先生成非矢量图，再交给人类用某些 skill 处理成发表级别的图：

1. 从参考范围的文章里找风格（定几种风格），再选出合适的风格。
2. 借助 image gen 直接生成非矢量图。原文写的是 codex，用户 2026-12-22 说明 Gemini、Claude、Codex 都可以。
3. 由 Claude 或 GPT 矢量化，转成 PDF 和 PPT。

## 每张图先说明存在的意义

在 `Writing/FIGURE_PLAN.md` 里每张图一行：图名、类别（头图 / 主图 / 其它）、对应的 claim 或 finding、读者 10 秒内应看出什么。对应不上 claim 的图不进正文。

## 步骤

1. **定风格：找同类 → 比特征 → 给方向 → 人选定**
   - 参考随项目走。换科研项目时，先读当前项目的方法、已有结果或可核验示例，为这张图重新找参考。用户为当前项目指定了参考图，或明确说要沿用旧图时，直接采用。继续修同一张图时复用已经选定的参考。
   - 用 `python tools/gallery.py search "<领域 + 图的用途>" --pattern <p> --min-year 2024` 找候选，并用 `python tools/gallery.py fetch <id>...` 取图。头图可查 `teaser` / `conceptual`，方法图可查 `architecture` / `pipeline`。画廊覆盖不足时，从当前领域论文的原文取相关图。看实际图面，候选多时拼成一张大图一起看。需要独立比较时，见 `third_party/aris/skills/shared-references/taste-calibration.md`。
   - 比特征：对挑出的 5–8 张，逐张看它用什么画面承载论点、放了哪些真实内容、文字有多少、颜色各表示什么、视线怎么走。已有旧图时把旧图放进来一起比，列出 3–5 个最大的差别。
   - 给方向：提 2–3 个，每个写清读者第一眼看到什么、用什么画面讲、借了哪张图的哪种表达，附一张草图或首版，并给出推荐。**人选定后再细画。**改已有的图、方向没有争议时，直接定点修改。
   - 在 `Writing/figures/<name>/STYLE.md` 记下比较结论、选定的方向和参考的出处、图号或画廊 ID，以及具体借鉴点。例如“用荧光标记直接指向原句，按同样的列逐项比较三种判定”。参考里的论文内容和结果不移植到当前研究。跨项目示例见 [PiVoT 引用核验图](references/cross-project-example.md)。
2. **出图：先选画法，再选画手**
   - 两种画法。文字、箭头和真实内容多的图（流程图、机制图、文件示意）优先**用代码画**，SVG 或 HTML 都行，字和连线能逐个控制，画完就是矢量。需要插画质感、实物或场景的图**用模型生图**，再走第 3 步。两者可以混用，例如只让模型画局部素材。
   - 画手不限定，用当前能用的。一个不可用就换另一个，不因此停下：

     | 画手 | 怎么出图 | 参考图怎么给 |
     |---|---|---|
     | Claude | 直接写 SVG / HTML 代码，渲染成图后自己看图修改 | 用 Read 打开图片 |
     | Codex | 原生生图；从 Claude 里调用走 `aris:paper-illustration-image2` 或批处理脚本 | `--image` 附图 |
     | Gemini | Antigravity CLI（`agy`）原生生图，走批处理脚本；有 `GEMINI_API_KEY` 时也可用 `third_party/aris/skills/paper-illustration/SKILL.md` | 作为生图工具的输入图片 |

   - 在 `STYLE.md` 记下实际用的画法和画手。成图的复核交给没画这张图的模型或全新上下文。
   - 不管谁来画，都把选定的图片文件作为实际视觉输入，并确认画手确实读到了图。若后端只能收文字或图片未读到，换能传图的入口，或明确标注所得仅为文字草稿。文件名、链接和风格笔记是溯源材料。
   - 用 `prompts/hero_figure.md` 写短 prompt，交代读者要理解的问题、案例和科研上必须准确的关系。保留关键名称、因果顺序、数据出处等必要约束，构图、分面、配色、插图与批注按参考和内容发挥。首版先判断方向，确有必要再比较多个候选。
   - 需要批量出图时，给每个图目录准备 `prompt.txt`，用 `bash tools/imagegen_batch.sh --reference <图片文件> Writing/figures/<name> [...]` 把图片附给画手。用 `--backend codex` 或 `--backend gemini` 指定后端，不指定时用已安装的，优先 Codex。可重复传 `--reference`。批处理用 Python + Pillow 解码核验三张 PNG；Python 不在默认路径时设置 `PYTHON_BIN`。失败重跑会保留旧图和运行日志，输入相同但缓存图损坏时也会重生成。批量任务的输出约定见 `prompts/imagegen_common.txt`。
   - 成图与参考并排看，指出参考的哪些表达方式在成图里起了作用。再核对图中文字、事件、箭头和证据语义。已有图风格对路时，优先定点修错，保留画面结构。
3. **矢量化（PDF 与 PPT）**
   - 可编辑重建：`ccfa:ccf-visual-composer` 的 editable-reconstruction 模式（`references/architecture-diagram-generation.md`、`references/editable-pptx.md`），或 `third_party/handoff-skills/draw-in-method`（输出原生 PPTX / Draw.io）；PPTX 细节用 `third_party/anthropic-skills/skills/pptx`。
   - 用代码画的图本来就是矢量，直接导出 PDF，再转成可编辑的 PPTX。
   - 重建时保留通过复核的分面、证据标记和批注关系。视频帧等素材可以嵌入，文字和连线保持可编辑。
   - 结构简单的流程图也可以用 `aris:figure-spec`（JSON → SVG → PDF）直接出矢量。
   - 最终交付：`<name>.pdf`（入稿）、`<name>.pptx`（可编辑）、原始生图 PNG 或绘图源码（留档）。
4. **QA**：编译后 `python tools/fig_qa.py Writing/paper/main.pdf --out Writing/figures/_qa --check --expect-figures <正文图数>` 检查图内最小字号、图幅、裁切。全文图片使用同一栏宽时加 `--width-mm <实测栏宽>`。检查报告 `needs_review`：含位图或没有可提取文字时，程序不能证明字号达标，`--check` 返回 2（待复核）；实际尺寸/裁切/可提取字号不合格返回 1。对待复核项查看最终 PDF 与可编辑源件，在 `STYLE.md` 记录图名、核查依据和结论；无文字的图片也注明。人工复核完成才可过门，再通读 PDF 确认风格一致。

## 过门

- FIGURE_PLAN.md 里每张图都对应 claim 或 finding；
- 已用选定参考作为视觉输入，`STYLE.md` 记录借鉴点；成图并排复核时能看出这些设计如何帮助阅读；
- 需要逐字或精确符号的标签与原文一致；事件次序、箭头和证据关系正确；
- 有 PDF 和可编辑 PPTX；fig_qa 的 `fails` 为空，`needs_review` 逐项完成复核并记录依据（正文图字号 ≥8pt、宽度等于栏宽）。程序的自动检查不代替位图文字复核。
