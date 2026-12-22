# 环节地图

每行：环节 → BigAuto skill → 主路由（先用它）→ 辅助 → 产物 → 过门 → 人。
上游路径相对仓库根目录；`aris:<skill>` 指 `third_party/aris/skills/<skill>/SKILL.md`，`ccfa:<skill>` 指 `third_party/ccfa/<skill>/SKILL.md`。

## 选题和调研

| 环节 | skill | 主路由 | 辅助 | 产物 | 过门 | 人 |
|---|---|---|---|---|---|---|
| 初步选题 | ba-topic | 执行模型与 DSH 百炼模型独立提案，沿用 `aris:idea-creator` 的发散与可行性检查 | `ccfa:ccf-idea-optimizer`、`tools/paper_pool.py`、papers.cool、`aris:arxiv`、`aris:research-review` | `Research/topic-board.md`、`Research/topic-work/<run>/` | 保留署名与合并记录，独立模型统一排序并反方审查至少前两名 | 勾选 |
| 调研记录 | ba-survey（贯穿） | `aris:research-wiki`（论文 / idea / 实验 / claim 四类页面 + 关系图） | `aris:research-lit`、`aris:arxiv`、`aris:semantic-scholar`、`aris:openalex`、`ccfa:ccf-literature-searcher` | `Research/research-wiki/` | 每篇有可核验 ID（arXiv / DOI / OpenReview） | — |
| 第一次收敛 | ba-converge | `aris:novelty-check` + `ccfa:ccf-idea-reviewer`（另一模型评审） | `tools/paper_pool.py stats`、`third_party/aris/skills/shared-references/reviewer-independence.md` | `Research/convergence.md` | 五条收敛标准（见 ba-converge） | 确认 |
| 第二次精读 | ba-deepread | `aris:research-refine`（→ `refine-logs/FINAL_PROPOSAL.md`） | `aris:research-lit` 精读、`ccfa:ccf-paper-writer` 的 `references/storyline-blueprint.md`、`aris:kill-argument` 思路 | `Research/deepread.md`、`Research/proposal.md` | 四项产出齐全 | 确认 proposal |

## 实验

| 环节 | skill | 主路由 | 辅助 | 产物 | 过门 | 人 |
|---|---|---|---|---|---|---|
| 预实验 | ba-pilot | `aris:experiment-bridge`（只跑 pilot 规模） | `ccfa:ccf-experiment-designer`、`aris:analyze-results`、`aris:result-to-claim` | `Experiment/pilot/<id>/` | 能复算、预期先写、能否定；附分析 | 定题 / 调整 |
| 主实验家族 | ba-main-exp | `aris:experiment-plan`（claim-driven）→ `aris:experiment-bridge` → `aris:run-experiment` / `aris:experiment-queue` | `hero/RULES.md`、`aris:ablation-planner`（机制方向）、`autoresearch-loop`（有单一指标时的 keep/discard 循环）、`ccfa:ccf-experiment-designer` | `Experiment/main/<exp>/EXP_CARD.md` | 展开门：结果 X 会多出哪句话或哪张图 | 统计检验需同意 |
| Findings | ba-findings | `aris:result-to-claim` | `aris:analyze-results`、`aris:experiment-audit`、`third_party/claim2evidence`（Audit 模式参考） | `Experiment/FINDINGS.md` | 每条：一句话结论 + 支撑证据 + 适用边界 | 进正文与否 |
| 补充实验 | ba-support-exp | `aris:kill-argument`（最强拒稿论证 + 裁决） | `aris:research-review`、`ai-scientist-v2` 审稿表、`ccfa:ccf-paper-reviewer` | `Experiment/support/REBUTTAL_MATRIX.md` | 每条反驳：补实验或改稿 | — |
| 回退 | bigauto | `references/rollback.md` | `third_party/aris/skills/shared-references/resumable-runs.md` | `bigauto.yaml` 的 `rollbacks` | — | 确认 |

## 写作和图表

| 环节 | skill | 主路由 | 辅助 | 产物 | 过门 | 人 |
|---|---|---|---|---|---|---|
| 格式 | ba-format | `ccfa:ccf-latex-templates` + `ccfa:ccf-submission-checker` | `aris:paper-compile`、`third_party/aris/skills/shared-references/venue-checklists.md`、`scholar-forge`（期刊画像） | `Writing/paper/` | 模板与目标期刊一致、编译零错误 | — |
| 写作 | ba-writing | `ccfa:ccf-paper-writer` + `ccfa:ccf-humanization` | `anti-defensive-writing`、`research-paper-writing`、`aris:paper-plan` / `aris:paper-write`、`third_party/aris/skills/shared-references/writing-principles.md`、`tools/prose_scan.py` | `Writing/STORYLINE.md`、`Writing/paper/` | 先对照同类（`skills/ba-writing/references/learn-from-peers.md`）、再大纲、再 intro 多版 | 选方向、故事线定稿 |
| 非数据图 | ba-figure | `tools/gallery.py`（风格参考）→ 用代码画，或由 Codex / Gemini 生图（`tools/imagegen_batch.sh`、`aris:paper-illustration-image2`、`handoff-skills/paperbanana`）→ 矢量化（`ccfa:ccf-visual-composer` editable-reconstruction、`handoff-skills/draw-in-method`、`aris:figure-spec`） | `paperbanana`（style_guides、Critic）、`anthropic-skills/skills/pptx` | `Writing/figures/<name>/` | 文字白名单、箭头、`tools/fig_qa.py` | 选风格 |
| 数据图 | ba-plot | `figmirror`（按参考图风格出 matplotlib） | `ccfa:ccf-visual-composer`（python-plot-recipes）、`aris:paper-figure`、`scienceplots`、`styles/bigauto.mplstyle` | `Writing/figures/<name>/` | 每图一个对比、`tools/fig_qa.py` | — |
| 表 | ba-table | `ccfa:ccf-paper-writer` 的 `references/table-style-guide.md` | `ccfa:ccf-visual-composer` 的 `references/figure-table-layout.md` | `Writing/tables/` | booktabs、caption 首句结论 | 主表 / 次表 |

## 宣传（可选）

| 环节 | skill | 主路由 | 辅助 | 产物 | 过门 | 人 |
|---|---|---|---|---|---|---|
| 宣传片 / video demo | ba-video | 五步流程（受众 → 参考片 → 素材 → 立意和脚本 → 样片与逐帧改） | `skills/ba-video/assets/VIDEO.md`、`skills/ba-video/references/retro.md` | `Writing/video/<name>/` | 文案确认后才渲染全片；定稿清单逐项核对 | 受众与参考片、素材、文案、样片 |

## 贯穿

| 环节 | skill | 主路由 | 辅助 |
|---|---|---|---|
| 错误鲁棒性 | ba-robust | `tools/experiment_review.py` + `third_party/aris/tools/run_state.py`（`third_party/aris/skills/shared-references/resumable-runs.md`）、`aris:experiment-queue` | `aris:monitor-experiment`、`aris:training-check`、`third_party/hero/skills/session-handoff`、`third_party/hero/skills/goal-pulse`、`third_party/aris/docs/SESSION_RECOVERY_GUIDE.md`、`third_party/aris/docs/WATCHDOG_GUIDE.md` |
| 审计链 | （按需） | `aris:experiment-audit` → `aris:result-to-claim` → `aris:paper-claim-audit` → `aris:citation-audit` → `aris:kill-argument` | `ccfa:ccf-integrity-auditor`、`scholar-forge/scripts` |
