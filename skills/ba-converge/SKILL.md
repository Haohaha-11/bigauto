---
name: ba-converge
description: "BigAuto 第一次收敛：第一轮调研后把候选收到 2–3 个，按客观事实淘汰、另一模型排序、查新三档结论，前几名进预实验。Use when the user says 收敛、筛选题、哪个值得做、淘汰哪些、查新, or after ba-topic candidates have been surveyed."
---

# ba-converge：第一次收敛

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「第一次收敛」：第一次调研之后选题应该收敛一次，进一步缩小。缺陷是没有淘汰标准，收敛就是拍脑袋。

## 收敛标准（飞书原文，已认可）

1. 只按客观事实淘汰：算力超过可用预算，或数据确定拿不到。
2. 新颖性和影响力只做标注，不在这一步淘汰。
3. 质量排序交给另一个模型做评审，执行者不给自己的 idea 打分。
4. 查新只有三种结论：可以做 / 谨慎做 / 放弃；判"放弃"必须点名一篇已发表论文。
5. 前 2–3 名跑预实验，再按结果重新排序。

## 步骤

1. 从 `bigauto.yaml` 的 `decisions` 读取人确认的选题编号，在 `Research/topic-board.md` 查对应候选，并读 `Research/research-wiki/`。用户直接在看板勾选时将决定同步到 `decisions`。两处冲突时先核对人的最新指示，选择仍不清楚时保留待确认项。
2. **客观淘汰**：逐个核对算力（对照 `bigauto.yaml` 的预算）和数据可得性；淘汰的写明是哪一条事实。现有硬件不等于预算上限，尚未确认的数据可得性不等于确定拿不到；这些未知项保留待核。
3. **查新**：对剩下的每个候选跑 `aris:novelty-check`。把它的结论映射成三档：可以做 / 谨慎做 / 放弃。判"放弃"时必须给出一篇已发表论文（标题 + 链接 + 它做了哪部分），否则最多判"谨慎做"。查新档位留给人决定是否继续，客观淘汰表仍按上一步的事实填写。新找到的论文入 research-wiki。
4. **排序**：用 `ccfa:ccf-idea-reviewer`（或 `aris:research-review`）在全新上下文里排序；评审输入只给候选卡片和 wiki 路径，不给执行者的看法。沿用 ba-topic 的锚点校准，记录实际评审模型。新会话或新 agent 只隔离上下文，不代表换了模型；模型与提案者相同或身份不可核实时，标记独立模型排序未完成。
5. 写 `Research/convergence.md`（模板 `templates/project/Research/convergence.md`）：保留者、被淘汰者及事实依据、查新结论表、排序与评审者身份、进入预实验的 2–3 个。
6. 停下来让人确认。

## 过门

- 每个淘汰都对应第 1 条里的一项事实；
- 每个"放弃"都点名了已发表论文；
- 排序来自执行者以外的评审；
- 明确列出进入预实验的 2–3 个候选，以及各自最便宜的预实验设想。

## 之后

确认收敛后，对拟进入预实验的候选做 ba-deepread。人确认 proposal 后再进入 ba-pilot。预实验结果回来后按第 5 条重新排序，写回 `convergence.md` 的"预实验后排序"一节。
