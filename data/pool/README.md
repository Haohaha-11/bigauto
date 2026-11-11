# 三大会论文池（top3.jsonl.gz）

飞书「初步选题」：品味需要外部参照，比如目标会议近两年收录的论文、范例论文（主要以三大会作为公开池）。

- 来源：Paper Copilot（[papercopilot/paperlists](https://github.com/papercopilot/paperlists)），ICLR / ICML / NeurIPS 2023–2026。
- 构建：`python tools/paper_pool.py fetch && python tools/paper_pool.py build`（原始 JSON 下载到 `~/.cache/bigauto/paperlists/`，不入库）。
- 每条字段：venue、year、id、title、status（Oral / Spotlight / Poster / Reject …）、tier（0 拒稿，1 录用，2 Spotlight，3 Oral）、track、area（primary area）、keywords、tldr、abstract（前 600 字）、rating（平均审稿分）、n_reviews、url。
- 不保留作者、邮箱、性别、ORCID、单位等个人字段。

## 当前版本（2026-11-11 构建，53,576 条）

| 会议-年份 | 条数 | 拒稿 | 有评分 | 有摘要 | 说明 |
|---|---:|---:|---:|---:|---|
| ICLR 2023 | 4,955 | 3,380 | 全部 | 全部 | 含拒稿，适合做好 / 差锚点 |
| ICLR 2024 | 7,407 | 5,147 | 全部 | 全部 | 同上 |
| ICLR 2025 | 3,703 | 0 | 0 | 0 | **只有录用标题与链接**（见下） |
| ICLR 2026 | 1,912 | 0 | 0 | 0 | 同上 |
| ICML 2023 | 1,865 | 0 | 0 | 1,828 | 只有录用论文，无评分 |
| ICML 2024 | 2,610 | 0 | 0 | 全部 | 同上 |
| ICML 2025 | 3,527 | 185 | 3,518 | 3,518 | |
| ICML 2026 | 6,341 | 0 | 全部 | 全部 | 无拒稿 |
| NeurIPS 2023 | 3,777 | 193 | 3,733 | 3,733 | |
| NeurIPS 2024 | 4,830 | 268 | 4,762 | 4,762 | |
| NeurIPS 2025 | 6,212 | 400 | 全部 | 全部 | |
| NeurIPS 2026 | 6,437 | 0 | 0 | 全部 | 无拒稿、无评分 |

ICLR 2025 / 2026：Paper Copilot 这两年的文件放在 Git LFS 上，构建机连不上 `media.githubusercontent.com`，暂用 topconf-gallery 的录用列表补位。换一台能访问的机器重跑 `fetch` + `build` 即可补全。

拒稿只在部分年份公开。做"好 / 差锚点"时，差锚点优先取 ICLR 2023/2024 和 NeurIPS 2023–2025 的拒稿。

## 注意

- 评分量表各会不同：ICLR 1–10，ICML 1–5，NeurIPS 2025 起 1–6（之前 1–10）。只在同一会议同一年内比较。
- tier 来自 status 字符串，个别 track（如 Datasets & Benchmarks、Position）的状态命名不同，按需用 `track` 字段过滤。
