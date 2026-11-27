---
name: ba-topic
description: "BigAuto 初步选题：执行模型与百炼模型独立提案，保留署名，由其它模型统一排序并做反方审查。Use when the user says 选题、找方向、给我几个 idea、这个方向能做什么、topic board, or starts a BigAuto project from a broad direction."
---

# ba-topic：初步选题

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「初步选题」的缺陷：选题容易变得狭隘，缺少 taste 和动机，不能并行给出多个 promising 的命题。关键是**范围、参考、有效动机**。

## 输入

方向描述、目标会议或期刊、算力与数据约束（写进 `bigauto.yaml`）。区分用户已有的资源与明确的硬约束；例如「有 CPU 和模型 API」不自动等于「禁止训练」或费用上限。预算、数据可得性未知时保留待核，不据此缩窄候选池。

## 步骤

1. **定范围（广度的来源）**：先用外部池子圈出这个方向的实际版图，再生成候选。参考物不够多是候选少的主因。
   - 主要会议公开池：默认覆盖 AAAI、ACL、CVPR、ECCV、EMNLP、ICCV、ICLR、ICML、NeurIPS、NAACL。先运行 `python tools/paper_pool.py venues` 查看集合，再用 `fetch --venues core --years 2023-2026` ，随后运行 `build` 将下载缓存生成检索池，再用 `stats "<关键词|同义词>"` 看各会各年的数量与录用分布。若指定自定义缓存，`fetch --cache` 与 `build --cache` 使用同一路径，`build --output` 与后续 `search/stats --pool` 使用同一文件，避免检索旧快照。需要更宽的范围时用 `fetch --venues all-major`。
   - 会议检索：`search "<关键词|同义词>" --venue aaai,acl,cvpr,eccv,iclr,icml,nips --year 2025`（也支持 `--year 2024-2025` 范围和 `--venue neurips` 别名）。检索短缩写（如 `RAG`、`RL`）避免子串误命中时加 `--regex` 并写词边界（如 `"retrieval|\\bRAG\\b"`）。`--status oral,spotlight` 只用于确实存在这些状态的会议；AAAI、ACL、CVPR、ECCV 的状态和评分口径保留原样，不与其他会议直接合并比较。
   - 最新预印本：先用 papers.cool（https://papers.cool/arxiv/<分类>）按分类和时间快速扫近期新文，记录页面 URL、访问日期和触发查询。对决定进入候选或调研的论文，再用 `aris:arxiv` 按 arXiv ID 或查询词核验标题、摘要、发布日期并下载或入库。
   - 证据边界：Paper Copilot 主要提供会议版图和录用信息，papers.cool 主要提供发现入口，arXiv 提供可核验的预印本记录。三者不能把同一篇论文计数三次。
   - 已有调研记录：`Research/research-wiki/query_pack.md`（有就读）。
2. **独立提案**：当前会话的执行模型（Codex、Claude 或实际执行者）自己提出候选，同时调用本机 DSH 已配置的百炼模型提出一批候选。两方使用同一版文献与约束，各自保存第一版后再交换结果。记录实际模型名或可核验的会话身份，记录百炼的实际模型回执。若两方会调用同一模型，给百炼提案另选一个已配置的模型。凭据由本机配置提供，产物只写模型身份、路由和回执标识。百炼不可用时保留已有草案并记录该路未完成。
   - 复用 `aris:idea-creator` 的领域扫描、多视角发散与客观可行性检查。在本阶段停在候选与可证伪方案，实际预实验由后续阶段执行。方向很粗时参考 `ccfa:ccf-idea-optimizer` 的 `references/frontier-ideation.md`。
   - 双方用同一格式写清命题、范围、近邻与差异、为什么现在做、最低成本证伪和所需资源。默认两方合计至少 8 个初始候选，合并后至少 5 个可选题。
3. **合并候选**：给原稿和评审候选稳定编号。按核心问题、机制和最小证伪条件识别重复。若互补提案回答同一研究问题、可以用同一组最小实验验证，也可以合并。保留所有原稿编号、各自署名及合并理由。把实质不同的假设留作独立候选。出版信息、资源或新颖性存疑时记录疑点，保留评审入口。
4. **统一排序**：把合并后的完整候选池、共同文献和统一评分规则一次交给未参与提案的模型，可用 `aris:research-review` 或 `ccfa:ccf-idea-reviewer` 的评审流程。评分材料可隐去署名，结果按候选编号回填署名。保留各维分数、权重或比较规则、总排序和理由，按评分明细核算；原稿和评审回执均保留。
   - 评审前先用参照锚定尺度（`third_party/aris/skills/shared-references/taste-calibration.md`）：优先从 ICLR、ICML、NeurIPS 的同一 primary area 取 3 篇高分 Oral/Spotlight 和 3 篇低分 Reject 作为好 / 差锚点。AAAI、ACL、CVPR、ECCV、EMNLP、ICCV、NAACL 等会议没有同样完整的公开评分时，保留其录用状态、track、award 和摘要证据，说明可用的校准范围。
   - 维度参考 `ccfa:ccf-idea-optimizer` 的 `references/research-taste.md`。评审模型须与所有提案模型不同，排序前记录实际模型。评审路由缺失时留待评审。
5. **对抗一轮**：在独立请求中把高排名候选交给未参与提案的模型，优先选与排序模型也不同的模型。按 `aris:research-review` 的 hard 难度或 `aris:kill-argument` 的攻防结构，给至少前两名写最强反对意见、近作重叠、替代解释和区分实验。先按候选编号校验回执格式和覆盖范围。回执格式无效时保留原件并拆开重试，回执有效但漏项时只重试缺少的编号。必评候选都有有效意见后，把意见和对看板的具体修订写下来，保留原始排序。
6. 写 `Research/topic-board.md`（模板 `templates/project/Research/topic-board.md`），停下来让人勾选。新一轮保留历史产物和已记录的人为决定。

## 产物轨迹

每轮在 `Research/topic-work/<run>/` 保存可回访的材料，并在看板上链接。可用 Markdown 或 JSON。记录最少包含：

| 阶段 | 应保留的内容 |
|---|---|
| 检索 | 本轮输入、查询、来源和去重后的论文清单 |
| 独立提案 | 两份初稿、原稿编号、提案模型、检索来源 |
| 合并 | 原稿编号到候选编号的对应关系，合并理由和保留的署名 |
| 排序 | 校准材料、实际评审模型、对全池的分项评分或比较依据、排序 |
| 对抗 | 实际反方模型、原始回执、对应候选编号、改了哪条假设或实验 |

## 产物：Research/topic-board.md

先给统一排序表，逐项显示候选编号、提案署名、名次和评审依据。每个候选一节：命题、原稿编号及完整署名、范围、三篇近邻与具体差异、动机、最低成本证伪、所需资源、评审排序与理由、反方意见及修订。文献范围、锚点和检索来源放在共享证据中。

## 过门

- 双方各有独立原稿，署名和编号能回溯；候选 ≥5 个，彼此有实质差异；
- 每个候选的范围、参考、动机三项都有具体内容和链接；
- 未参与提案的模型在校准后对完整的合并候选池做过统一排序；
- 至少前两名由未参与提案的模型做过反方审查，并保留修订记录。

## 人

人勾选进入调研的候选，写进 `bigauto.yaml` 的 `decisions`。

## 注意

- 新颖性和影响力在这一步只做标注，不淘汰（淘汰在 ba-converge，且只按客观事实）。
- 会议评分量表各会不同（ICLR 1–10、ICML 1–5、NeurIPS 2025 起 1–6），只在同一会议同一年内比较。没有公开评分的会议使用录用状态、track、award 和摘要作为来源标记，不补造分数。部分年份只有录用标题（见 `data/pool/README.md`）。
