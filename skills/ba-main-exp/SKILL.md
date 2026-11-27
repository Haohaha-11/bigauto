---
name: ba-main-exp
description: "BigAuto 主实验家族：围绕定好的选题展开实验（广度、机制、趋势和边界、后果），每个实验先过展开门，不做防御性实验和默认统计检验。Use when the user says 主实验、扩大实验、实验家族、下一步做什么实验、跑主表, or after ba-pilot."
---

# ba-main-exp：主实验家族

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「主实验家族」：扩大实验，围绕要论证的选题形成主要实验家族，这是时间投入最大的阶段。**不要陷入过分论证，而是应该展开；不要去跑太多统计学检验和防御性实验。**

## 现象与根因（飞书原文）

现象：主实验变成对少数几个数字的反复认证，实验越做越多，findings 却没有增加。根因：
- 和防御性写作同一个根源：不知道哪个 claim 真正重要，就把每个数字都认证一遍；
- 重跑不用动脑，设计新实验要判断，AI 倾向挑不需要判断的事做；
- 诚信规则只管"别出错"，不管"有没有东西"，约束只有下限、没有方向，实验就自然往审计方向长。

执行期间同时遵守 `third_party/hero/RULES.md`（尤其 R — Rubrics、O — Overbuild）。

## 两件事要分清

- **实验卫生要保留**：多个随机种子、误差线、公平的基线、失败结果留在分母里。这些成本低，内建在运行层里默认就做；不算单独的实验，正文里也不占篇幅。
- **防御性实验移出主实验家族**：整轮重复、换抽样重新拟合、堆显著性检验，唯一的产出是"这个数站得住"。挪到 ba-support-exp，每个对应一条具体反驳。

## 展开的四个方向

| 方向 | 问什么 | 常用上游 |
|---|---|---|
| 广度 | 换模型、换数据集、换规模，现象还在不在 | `aris:experiment-plan`、`aris:experiment-queue`（网格） |
| 机制 | 用消融、干预回答为什么会这样 | `aris:ablation-planner` |
| 趋势和边界 | 结果随某个变量怎么变，在哪里失效 | `aris:experiment-queue` 扫参 |
| 后果 | 这个发现会让下游改变什么 | `ccfa:ccf-experiment-designer` |

有单一可机械评估的指标、要做大量迭代优化时，可以用 `third_party/autoresearch-loop`（修改 → 验证 → 保留 / 丢弃循环）。

## 展开门（每个实验跑之前）

在 `Experiment/main/<exp>/EXP_CARD.md`（模板 `templates/project/Experiment/main/EXP_CARD.md`）写下：
- 属于哪个方向（广度 / 机制 / 趋势和边界 / 后果）；
- **如果结果是 X，文章会多出哪句话或哪张图**；如果结果是 Y 呢；
- 成本估计。

如果唯一能多出来的话是"结果稳定"，这个实验不属于主实验家族，转到 ba-support-exp 或不做。

## 统计检验

一个效应如果要堆统计检验才看得出来，它本身就不适合当主 finding。更好的做法是继续展开，找到效应明显的设定（更大的规模、更极端的条件），让图自己说话。统计检验是给接近噪声的比较用的，不是默认动作。

例外：偏统计的期刊、讲负结果的文章对检验要求高。这时检验算格式要求，写进 ba-format 的期刊档案、按期刊触发。**统计检验类实验，等人主动同意了再做。**

## 步骤

1. 从 `Research/proposal.md` 和 `Experiment/pilot/` 出发，用 `aris:experiment-plan` 生成 claim-driven 的实验路线（`EXPERIMENT_PLAN.md`），按四个方向归类；每个实验写 EXP_CARD 过展开门。
2. 用 `aris:experiment-bridge` / `aris:run-experiment` / `aris:experiment-queue` 执行；`aris:monitor-experiment`、`aris:training-check` 盯长任务；远程和续跑按 ba-robust。
   开跑前在 EXP_CARD 标注是否包含统计检验；包含时关联 `bigauto.yaml` 中覆盖本实验与检验范围的人工同意记录，缺记录则只暂停该检验，不把期刊要求当作人的同意。
3. 每个实验跑完：在 EXP_CARD 里写结果、对照"如果 X 会多出什么"、下一步往哪个方向展开。
4. 积累到能形成 finding 时进入 ba-findings；需要时交替进行。
5. 结果推翻预实验时，按 `skills/bigauto/references/rollback.md` 提议回退。

## 过门（进入写作主体之前）

- 主实验家族里每个实验都对应一个潜在的新 finding 或新图；
- 防御性实验只出现在 ba-support-exp，每个对应一条具体反驳；
- 统计检验类实验都有人同意的记录（`bigauto.yaml` decisions）。
