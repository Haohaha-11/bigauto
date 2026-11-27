---
name: ba-survey
description: "BigAuto 调研记录：把读过的文献结构化存进项目 Research/research-wiki，能回访、引用可核验。Use when the user says 调研、读文献、相关工作、把这篇记下来、我们之前读过什么, or whenever a BigAuto stage reads papers."
---

# ba-survey：调研记录（贯穿全程）

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「调研记录」的缺陷：初读调研之后记录没有保留，以后回访调研的结果做不到。做法：记录要结构化、能回访，引用要能核验（AI 编造引用是硬伤）；**后面写相关工作时，主要引用记录里的文献**。

## 存储

用 ARIS 的 `aris:research-wiki`，位置固定在 `Research/research-wiki/`。在项目根目录执行 `python -X utf8 <BigAuto仓库>/third_party/aris/tools/research_wiki.py init Research/research-wiki`（Windows 下加 `-X utf8` 或 `PYTHONUTF8=1`，避免 `stats` 输出表情符号报编码错误）。它已经有我们要的结构：
- `papers/<slug>.md` 一篇一页；`ideas/`、`experiments/`、`claims/` 与论文之间有类型化关系 `graph/edges.jsonl`；
- `gap_map.md` 记录领域空白，`query_pack.md` 是给选题用的压缩摘要；
- `log.md` 是只追加的时间线。

## 步骤

1. 检索：会议论文先用 `tools/paper_pool.py search`，范围覆盖 AAAI、ACL、CVPR、ECCV、EMNLP、ICCV、ICLR、ICML、NeurIPS、NAACL 及 `venues` 命令列出的其他主要会议；最新发现先从 papers.cool 进入，再用 `aris:arxiv` / `aris:semantic-scholar` / `aris:openalex` 按来源核验；需要按 CCF 等级和来源质量筛选时使用 `ccfa:ccf-literature-searcher`。papers.cool 的页面 URL、访问日期和查询词保留在调研日志里，不能把页面摘要当作唯一证据。
2. 入库：先核对 wiki 是否已有同一 arXiv ID、DOI 或 OpenReview ID（注意 `research_wiki.py ingest_paper` 仅自动按 `arxiv_id` 与标题 `slug` 去重，DOI 与 OpenReview ID 需先检索 `Research/research-wiki/papers/` 人工核重）。用 `python -X utf8 <BigAuto仓库>/third_party/aris/tools/research_wiki.py ingest_paper Research/research-wiki --arxiv-id <id>`，批量可用 `sync Research/research-wiki --arxiv-ids <id1,id2>`。同一条目可以补充多个已核验 ID。
   - 只有 DOI 或 OpenReview ID 时，从出版方或 OpenReview 论坛核对标题、作者、年份、会议，再用 `ingest_paper Research/research-wiki --title <标题> --authors <逗号分隔的作者> --year <年份> --venue <会议>`。有 DOI 时附 `--external-id-doi <doi>`。有 OpenReview ID 时在生成页面的 `external_ids` 下补 `openreview: <id>`、在日志写论坛链接，然后用同一脚本运行 `rebuild_index Research/research-wiki` 和 `rebuild_query_pack Research/research-wiki`。只给核验过的论文入库。
3. 精读的论文用 `aris:wiki-enrich` 补全页面里的 TODO 段落。
4. 每轮调研结束，在 `log.md` 追加一条：这一轮为哪个环节服务、读了哪些、改变了什么判断。

## 过门

- 本轮读过的论文都在 wiki 里，且都有可核验 ID；
- 选题、收敛、精读环节引用的论文都能在 wiki 里找到对应页面。

## 写作时

相关工作只从 wiki 取文献；需要新增文献时先入库再引用。投稿前跑 `aris:citation-audit`（存在性、元数据、语境），BibTeX 一致性可用 `third_party/scholar-forge/scripts/` 下的检查脚本。
