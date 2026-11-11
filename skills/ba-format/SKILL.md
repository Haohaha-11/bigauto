---
name: ba-format
description: "BigAuto 格式：先定目标期刊或会议的官方模板并保证编译、页数、匿名、参考文献样式正确；期刊特有要求（统计检验、子目录、字体）写进期刊档案。Use when the user says 格式、模板、投哪个刊、页数、投稿检查、编译论文, or at the start of ba-writing."
---

# ba-format：格式与模板

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「写作和图表呈现」总要求：**格式一定要正确，或者说对应期刊的模板一定要正确。** 格式是最容易机械检查的一类，单独成一环，写作开始前就定下来。

## 步骤

1. **定模板**：在 `bigauto.yaml` 写明目标 venue（会议 + 年份 + track，或期刊）。
   - 会议：从 `third_party/ccfa/ccf-latex-templates/<VENUE>/` 取模板（覆盖 160+ 个 CCF 会议与 ACM / IEEE / Springer 通用模板）；`ccfa:ccf-paper-writer` 的 `references/venue-guides/<venue>.md` 有对应的写作约定。
   - 期刊或模板库里没有的：以官方作者指南为准，在线核对当年版本（`ccfa:ccf-submission-checker` 要求核对当年官方规则），`third_party/scholar-forge` 的期刊画像流程可参考。
   - 初始化到 `Writing/paper/`，先编译通过空模板。
2. **期刊档案**：在 `Writing/paper/VENUE.md` 记录这个 venue 的硬性要求，至少包括：页数上限（是否含参考文献）、匿名要求、引用格式、摘要字数、关键词数、图内字体建议、源文件结构（例如 Springer 不接受子目录）、是否要求统计检验或可复现声明、AI 使用披露。ba-main-exp 的"统计检验按期刊触发"读这里。
3. **编译**：`aris:paper-compile`（编译、修错、核对输出）。
4. **投稿前检查**：`ccfa:ccf-submission-checker`（模板、页数、匿名、PDF、元数据、可复现性）+ `third_party/aris/skills/shared-references/venue-checklists.md`。

## 过门

- 使用目标 venue 当年的官方模板，`VENUE.md` 写明来源链接和读取日期；
- 编译零 error、无 undefined reference、无超过 10pt 的 overfull；
- 页数、匿名、引用格式符合 `VENUE.md`。
