---
name: ba-plot
description: "BigAuto 数据图：先确定范围（参考论文的图）、再确定数据图类型、再按参考风格用库绘制；每张图承载一个对比并有一句 takeaway。Use when the user says 数据图、画结果图、plot、曲线、柱状图、实验图、按某篇论文的风格画, or when ba-findings produces figure-worthy results."
---

# ba-plot：数据图

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「图表呈现」：数据图要先阐释每张图分别存在的意义；AI 制数据图信息密度很低，字体用得不好，样式很单一，不够精美。流程：

1. 确定范围；
2. 确定数据图类型；
3. 审美……直接借助库绘制。

## 步骤

1. **意义**：在 `Writing/FIGURE_PLAN.md` 写这张图对应的 finding，以及读者应看出的那个对比（谁比谁、随什么变化、在哪里失效）。一张数据图至少承载一个对比（≥2 条序列或 ≥2 个条件）。单条曲线也可以比较多个条件并展示趋势或失效边界；是否进正文取决于它支撑的 finding，不按曲线条数决定。
2. **确定范围（参考图）**：从目标 venue 或同领域高等级论文里找 1–3 张同类结果图作为风格参考（论文 PDF 截图即可；`tools/paper_pool.py search` 找论文）。放进 `Writing/figures/<name>/refs/`。和现有的图（没有就和数据）并排比较：它们用什么图型表达同类对比、一张图里放了多少信息、怎么标注重点，再决定借哪几点。
3. **确定类型**：按要表达的对比选图型，参考 `ccfa:ccf-visual-composer` 的 `references/plot-inspiration-map.md` 和 `references/figure-design-library.md`；不要默认柱状图和折线图。
4. **绘制**：
   - 有参考图时用 `figmirror`（`third_party/figmirror/.claude/skills/figmirror`）：给参考图和数据，Drawer / Reviewer 循环输出可编辑的 matplotlib 脚本和 PDF。
   - 无参考图时用 `ccfa:ccf-visual-composer` 的 python-plotting 模式（`resources/python/ccfa_plot_recipes.py`），或 `aris:paper-figure`。
   - 样式底座：`styles/bigauto.mplstyle`（Times、8pt 下限、Okabe-Ito、去顶右脊线、默认启用 constrained layout）；期刊另有要求时叠加 `third_party/scienceplots` 的对应样式。尺寸用 `tools/bigauto_style.py` 按栏宽出图，使用预设或给 `figure()` 传入实测的 `width_inches`，导出时保留画布尺寸。注意 matplotlib 数学下标默认按 0.7× 缩放，8pt 正文字号下的下标会变成约 5.6pt 触发 `fig_qa.py --min-pt 8`；含上下标公式时优先用无下标文本或提高该标签字号。
   - 数据只来自 `Experiment/` 下的结果文件，脚本放在 `Writing/figures/<name>/build.py`，能一条命令重画。
5. **caption**：第一句是 takeaway，第二句写设定（分母、模型、条件），误差注明是什么区间。
6. **QA**：`python tools/fig_qa.py Writing/paper/main.pdf --check --expect-figures <正文图数>`。全部图采用同一栏宽时加 `--width-mm <实测栏宽>`；有多个宽度时逐图比对报告。`--check` 返回 1 表示检测到不合格项，返回 2 表示含位图或无可提取文字、字号待人工复核；在图目录记录对最终 PDF 和源件的复核依据与结论，不能把待复核当作通过。小多图共享坐标轴和图例，空面板不进正文，同一实体全文同色。

## 过门

- 每张图对应 FIGURE_PLAN 中的一个 finding 和一个对比；
- 脚本可复跑、数据路径可追溯；
- fig_qa 的 `fails` 为空，`needs_review` 已逐项复核并记录；caption 首句是结论。
