# 主要会议论文池（top3.jsonl.gz）

`top3.jsonl.gz` 是历史文件名，当前内容已经扩展为主要会议论文池。它提供选题阶段所需的会议版图、录用状态和可用的评分信号。最新预印本由 papers.cool 发现，再通过 arXiv 核验和入库，不直接混进会议录用统计。

## 覆盖范围

默认核心集合由以下会议组成：

```text
AAAI ACL CVPR ECCV EMNLP ICCV ICLR ICML NeurIPS NAACL
```

`python tools/paper_pool.py venues` 会列出核心集合和 `all-major` 集合。后者覆盖 Paper Copilot 当前可用的主要会议，包括 ACM MM、AISTATS、COLM、COLT、CoRL、ICRA、IJCAI、IROS、KDD、RSS、SIGGRAPH、UAI、WACV 和 The Web Conference。

会议目录名沿用上游数据源的命名，NeurIPS 使用 `nips`。ECCV 只在偶数年份举办，Paper Copilot 中对应 `eccv2018`、`eccv2020`、`eccv2022` 和 `eccv2024` 等文件。某个会议或年份缺少上游文件时，构建会报告 `missing`，不会伪造空记录。

## 构建

```bash
python tools/paper_pool.py venues
python tools/paper_pool.py sources
python tools/paper_pool.py fetch --venues core --years 2023-2026
python tools/paper_pool.py build
```

原始 JSON 下载到 `~/.cache/bigauto/paperlists/`，不入库。需要覆盖更大的会议集合时使用 `--venues all-major`，也可以显式传入逗号分隔的会议名。

## 统一字段

每条记录包含：

```text
venue、venue_name、year、id、title、status、award、tier、track、area、
keywords、tldr、abstract、rating、n_reviews、quality_signal、source、url
```

`quality_signal` 用来区分 `review_score` 和 `venue_status`。有公开审稿分数的会议可以在同一会议同一年内比较评分。AAAI、ACL、CVPR、ECCV、EMNLP、ICCV 和 NAACL 等会议的记录通常主要依赖录用状态、track、award 和摘要，缺失评分时保持为空，不补造分数。

`source` 通常是 `paperlists`。当 Paper Copilot 的某个会议年份缺少数据而画廊池提供录用标题时，来源会标为 `gallery-pool`，这类记录只有标题和链接，不能用于审稿分数统计。

不保留作者、邮箱、性别、ORCID、单位等个人字段。

## 检索

```bash
python tools/paper_pool.py search "retrieval|retrieval-augmented|\\bRAG\\b" --regex \
  --venue aaai,acl,cvpr,eccv,iclr,icml,nips \
  --year 2025 --status oral,spotlight -n 30

python tools/paper_pool.py stats "long video|temporal grounding|video memory" --year 2024-2025
```

搜索使用标题、关键词、领域、TLDR 和摘要前 600 字做词面匹配。默认按字面关键词匹配，`|` 分隔多个备选词（不会误解 `C++` 或括号）；需要使用 `\bRAG\b` 等正则表达式时显式加 `--regex`。它适合做可复现的范围统计和初步召回，papers.cool 与 arXiv 的最新论文发现和正式入库由 `ba-topic`、`ba-survey` 以及 ARIS 的 `aris:arxiv` 负责。

## 证据口径

- Paper Copilot 用于会议版图、录用状态和可用的审稿信息。
- papers.cool 用于快速发现近期 arXiv 新文，页面 URL、访问日期和查询词要进入调研日志。
- arXiv 用于核验预印本 ID、标题、摘要、日期和 PDF，并作为研究 wiki 的入库依据。
- 同一篇论文可能同时出现在多个来源中，按 arXiv ID、DOI、OpenReview ID、会议论文 ID 和规范化标题去重。
- 评分只在同一会议同一年内比较。不同会议的 Oral、Poster、Findings、Technical 等状态保留原始含义。
