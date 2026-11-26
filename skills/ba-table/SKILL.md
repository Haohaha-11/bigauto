---
name: ba-table
description: "BigAuto 表：区分主表与次表（正文还是附录），按 booktabs 规范排版，caption 首句是结论。Use when the user says 做表、主表、结果表、表格排版、这个表放哪, or when ba-findings marks results for tables."
---

# ba-table：表

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「图表呈现」：表分主表、次表（放正文还是附录）；AI 制表的排版很差，不知道怎么安排表。这是两件事：排版是机械活，取舍跟着故事线走。

## 取舍（放哪里、放几张）

- 主表只放直接回答核心问题的数字，正文 1–2 张；每张主表对应 `Experiment/FINDINGS.md` 里标为"正文"的 finding。
- 其余（完整网格、逐数据集明细、超参、补充实验）进附录。
- 表在首次引用的同页或下一页。
- 决定写进 `Writing/FIGURE_PLAN.md` 的表一节（表名、对应 finding、正文 / 附录），人可在 ba-findings 时一并确认。

## 排版

按 `ccfa:ccf-paper-writer` 的 `references/table-style-guide.md`，版面与图表混排按 `ccfa:ccf-visual-composer` 的 `references/figure-table-layout.md`。要点：
- booktabs（`\toprule / \midrule / \bottomrule`），无竖线；分组列头用 `\cmidrule(lr)`；数值用 siunitx 的 `S` 列按小数点对齐；
- 列头含单位，单元格不重复单位；缩写在表注展开；最优值标记方式全文统一；
- caption 第一句是 takeaway，第二句是设定（分母、模型、条件）；
- 宽表用 `table*`，字号不小于 7pt，不靠 `\resizebox` 硬缩。

## 生成

表的数字从 `Experiment/` 的结果文件生成（脚本放 `Writing/tables/<name>.py`，输出 `<name>.tex`），不手抄。`aris:paper-figure` 也能从结果生成表格。

## 过门

- 主表 ≤2 张且每张对应正文 finding；
- 表由脚本生成；排版符合上面的要点；
- `aris:paper-claim-audit` 核对正文数字与表一致。`tools/fig_qa.py` 不负责表格识别与验收；表的字号、宽度和裁切需在编译后对照渲染页面检查。
