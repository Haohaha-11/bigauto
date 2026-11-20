---
name: ba-topic
description: "BigAuto 初步选题：并行给出多个 promising 的候选命题，每个写清范围、参考和动机，并经过一轮对抗。Use when the user says 选题、找方向、给我几个 idea、这个方向能做什么、topic board, or starts a BigAuto project from a broad direction."
---

# ba-topic：初步选题

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「初步选题」的缺陷：选题容易变得狭隘，缺少 taste 和动机，不能并行给出多个 promising 的命题。关键是**范围、参考、有效动机**。

## 输入

方向描述、目标会议或期刊、算力与数据约束（写进 `bigauto.yaml`）。

## 步骤

1. **定范围（广度的来源）**：先用外部池子圈出这个方向的实际版图，再生成候选。参考物不够多是候选少的主因。
   - 主要会议公开池：默认覆盖 AAAI、ACL、CVPR、ECCV、EMNLP、ICCV、ICLR、ICML、NeurIPS、NAACL。先运行 `python tools/paper_pool.py venues` 查看集合，再用 `fetch --venues core --years 2023-2026` 和 `stats "<关键词|同义词>"` 看各会各年的数量与录用分布。需要更宽的范围时用 `fetch --venues all-major`。
   - 会议检索：`search "<关键词|同义词>" --venue aaai,acl,cvpr,eccv,iclr,icml,nips --year 2025`。`--status oral,spotlight` 只用于确实存在这些状态的会议；AAAI、ACL、CVPR、ECCV 的状态和评分口径保留原样，不与其他会议直接合并比较。
   - 最新预印本：先用 papers.cool（https://papers.cool/arxiv/<分类>）按分类和时间快速扫近期新文，记录页面 URL、访问日期和触发查询。对决定进入候选或调研的论文，再用 `aris:arxiv` 按 arXiv ID 或查询词核验标题、摘要、发布日期并下载或入库。
   - 证据边界：Paper Copilot 主要提供会议版图和录用信息，papers.cool 主要提供发现入口，arXiv 提供可核验的预印本记录。三者不能把同一篇论文计数三次。
   - 已有调研记录：`Research/research-wiki/query_pack.md`（有就读）。
2. **生成候选**：调用 `aris:idea-creator`（它会先做 landscape survey，再多视角并行生成、做可行性门、跨模型评审）。方向很粗时先用 `ccfa:ccf-idea-optimizer` 的 `references/frontier-ideation.md` 拉开候选之间的差异。数量按 effort，默认 ≥8 个初始候选、保留 ≥5 个进看板。
3. **品味（排序）**：执行者不给自己的候选打分。
   - 排序交给另一个模型或全新上下文（`aris:research-review`，或 `ccfa:ccf-idea-reviewer`）。
   - 评审前先用参照锚定尺度（`third_party/aris/skills/shared-references/taste-calibration.md`）：优先从 ICLR、ICML、NeurIPS 的同一 primary area 取 3 篇高分 Oral/Spotlight 和 3 篇低分 Reject 作为好 / 差锚点。AAAI、ACL、CVPR、ECCV、EMNLP、ICCV、NAACL 等会议没有同样完整的公开评分时，保留其录用状态、track、award 和摘要证据，单独说明口径。
   - 维度参考 `ccfa:ccf-idea-optimizer` 的 `references/research-taste.md`。
4. **动机**：每个候选回答"为什么现在做"和"怎么证明这件事必要"。能指向一个最便宜的小实验来证明必要性的，优先。
5. **对抗一轮**：对排名靠前的候选做一次反方论证（ARIS 的做法；`aris:research-review` 用 hard 难度，或按 `aris:kill-argument` 的攻防思路对 idea 做）。对抗意见写进看板，不直接淘汰。
6. 写 `Research/topic-board.md`（模板 `templates/project/Research/topic-board.md`），停下来让人勾选。

## 产物：Research/topic-board.md

每个候选一节：命题一句话；范围（按会议和来源分组的数量与等级分布、最近 3 篇最相关论文及链接）；参考（会议锚点、papers.cool 发现记录和 arXiv ID）；动机（为什么现在、必要性的证据或最便宜的证明实验）；评审排序与理由（注明评审者身份）；对抗意见；所需资源。

## 过门

- 候选 ≥5 个，彼此不是同一机制的小变体；
- 每个候选的范围、参考、动机三项都有具体内容和链接；
- 排序来自执行者以外的评审，且做过锚点校准；
- 至少前两名做过对抗。

## 人

人勾选进入调研的候选，写进 `bigauto.yaml` 的 `decisions`。

## 注意

- 新颖性和影响力在这一步只做标注，不淘汰（淘汰在 ba-converge，且只按客观事实）。
- 会议评分量表各会不同（ICLR 1–10、ICML 1–5、NeurIPS 2025 起 1–6），只在同一会议同一年内比较。没有公开评分的会议使用录用状态、track、award 和摘要作为来源标记，不补造分数。部分年份只有录用标题（见 `data/pool/README.md`）。
