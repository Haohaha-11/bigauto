---
name: ba-writing
description: "BigAuto 写作：预实验后即开始，先看同类怎么写、对比特征、定修改方向和故事，再列大纲、多版打磨 intro；讲领域和工作而不是陷在工作本身；不写防御性文字。Use when the user says 写论文、写 intro、故事线、大纲、写摘要、改 abstract、同类论文怎么写、改写、润色、去防御, or after ba-pilot passes."
---

# ba-writing：写作

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「写作」：
- 预实验结束之后就可以开始写作。重点是展示 Motivation 和讲故事的思路，这是写作的血肉：为什么要做这个工作；在领域中的定位；工作的价值（贡献点）；工作的论证和实验思路。
- 流程：人类主要确定一条能说服自己和 coworker 的故事线。先列大纲，然后重点写 intro 的故事线（需要多版优化）。
- 缺陷：AI 一致的弱点是防御性写作、论证不够宏大，容易陷入工作本身，而不是领域和工作。
- 要求：千万不要防御性写作，要有人类写作的成就感。
- 用户补充（2026-12-22）：先找类似的怎么做，再对比特征，然后提出修改方向和故事。

## 用到的上游

| 用途 | 上游 |
|---|---|
| 同类对照 | `references/learn-from-peers.md`、`tools/prose_compare.py`；例文分析可参考 `ccfa:ccf-paper-writer` 的 `references/exemplar-style-analysis.md` |
| 故事线结构 | `ccfa:ccf-paper-writer` 的 `references/storyline-blueprint.md`、`references/section-modules.md` |
| 自然的学术语言 | `ccfa:ccf-humanization`（CCFA 每个 skill 的前置） |
| 反防御 | `third_party/anti-defensive-writing/skills/anti-defensive-writing/SKILL.md`（新闻发布会原则：论文是发布，不是进度汇报）；`third_party/aris/skills/shared-references/writing-principles.md` 的 Launch Mindset |
| 分节写法 | `third_party/research-paper-writing/research-paper-writing/`（彭思达笔记整理的 Abstract / Intro / Method / Experiments 指南） |
| 起草与编译 | `aris:paper-plan`（大纲）、`aris:paper-write`（逐节 LaTeX）、`aris:paper-writing`（全流程） |
| 检查 | `tools/prose_scan.py`（禁用词、防御句式、段末 limitation 计数）、`aris:paper-claim-audit`、`aris:citation-audit` |

## 步骤

写和改都从同类对照开始，做法见 [learn-from-peers](references/learn-from-peers.md)：找同类 → 比特征 → 提出 2–3 个方向和故事 → 人选定。整篇论文在第 1 步做一次；之后重写摘要、intro 或某一节时，对那一节再做一次。**直接改已有稿子时，从对照进入，不必补走前面的步骤。**

1. **开故事线**（预实验过门后）：`Writing/STORYLINE.md`（模板在 `templates/project/Writing/`）。
   - 先做同类对照，记进 `Writing/refs/storyline/COMPARE.md`；
   - 领域叙事直接取 `Research/deepread.md`；
   - 回答四个问题：为什么做、领域定位、贡献点、论证和实验思路；
   - 每个贡献点指向一条 finding（主实验后补齐）和一张图或表。
2. **大纲**：用 `aris:paper-plan` 生成各节大纲，写回 STORYLINE.md。
3. **intro 多版**：先对照 5–8 篇同类 intro，再就同一条主线写 2–3 版（例如从领域趋势切入 / 从反常现象切入 / 从实际代价切入），每版标注差异，交给人选或合并。intro 第一段讲领域，不讲本文。
4. **人定故事线**：停下来让人定稿 STORYLINE.md。之后的每一节都对照它写。
5. **正文**：按 `ccfa:ccf-paper-writer` 或 `aris:paper-write` 逐节写进 `Writing/paper/`；分节写法参考 research-paper-writing。主实验和 findings 回来时更新对应节，不推倒重来。
6. **去防御**：每写完一节，按 anti-defensive-writing 的规则改一遍，再跑 `python tools/prose_scan.py Writing/paper/main.tex`。交付检查加 `--check`，出现禁用词时命令失败。防御句式和段末否定句仅列为待复核候选，不用正则或句数判定它们是否应删除；由人工或独立评审结合 finding 与证据判断。保留真实的负结果、适用边界、分母和协议事实；删掉没有信息量的免责句、段末习惯性 limitation、重复的范围声明。每个 finding 在正文只讲一次。
7. **核对**：数字与表一致（`aris:paper-claim-audit`），引用都在 research-wiki 里且存在（`aris:citation-audit`）。

## 过门

- 故事线、摘要和 intro 各有 `Writing/refs/<section>/COMPARE.md`，方向由人选定；
- STORYLINE.md 由人定稿，贡献点 ≤4 条且每条指向 finding 和图表；
- intro 第一段是领域级陈述；
- prose_scan 禁用词为 0；候选语句经人工或独立评审复核，无信息免责已清理，真实负结果与适用边界保留；
- claim 审计与引用审计通过。
