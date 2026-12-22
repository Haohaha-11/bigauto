# 项目目录

飞书「调研记录」：文件夹以项目为单位组织，每个项目有三个大文件夹。用 `bash tools/install.sh <dir> --init` 安装 skill 并从 `templates/project/` 初始化（已有文件不覆盖）。

```
<project>/
  bigauto.yaml              # 当前环节、过门记录、人的决定、回退记录
  Research/
    research-wiki/          # ARIS research-wiki：papers/ ideas/ experiments/ claims/ graph/
    topic-board.md          # ba-topic
    topic-work/<run>/       # ba-topic 各轮检索、署名初稿与评审回执
    convergence.md          # ba-converge
    deepread.md             # ba-deepread：差异表、质疑我们的论文、领域叙事
    proposal.md             # ba-deepread：人能看明白、有说服力的故事和 proposal
  Experiment/               # code 放 GitHub；ckpt 不进 git
    code/                   # 实验代码（独立 git 仓库或子模块）
    ckpt/                   # checkpoint，.gitignore
    pilot/<id>/             # ba-pilot：PILOT.md、冻结数据、脚本、结果
    main/<exp>/             # ba-main-exp：EXP_CARD.md、脚本、结果
    support/                # ba-support-exp：REBUTTAL_MATRIX.md 与对应实验
    FINDINGS.md             # ba-findings
  Writing/                  # 放 GitHub
    refs/<section>/         # 同类原文与 COMPARE.md（ba-writing）
    STORYLINE.md            # 大纲 + intro 主线的各个版本
    FIGURE_PLAN.md          # 每张图对应哪条 claim / finding
    paper/                  # 期刊模板与正文（ba-format 初始化）
    figures/<name>/         # 每张图一个目录：参考、prompt、候选、成品、qa
    tables/                 # 表的数据与 .tex
    video/<name>/           # ba-video（可选）：VIDEO.md、样片、成片、源码
```

ARIS 的产物（`IDEA_REPORT.md`、`refine-logs/`、`EXPERIMENT_PLAN.md`、`EXPERIMENT_LOG.md`、`.aris/`）默认写在项目根目录，保持原样；BigAuto 的文件引用它们，不搬动。

## bigauto.yaml

```yaml
project: <name>
direction: <broad research direction>
venue: <target venue or journal>
budget:
  compute: <e.g. 8×H100 for 2 weeks / unknown>
  api: <e.g. no limit / 500 CNY / unknown>
  data: <e.g. public datasets / unknown>
stage: topic | survey | converge | deepread | pilot | main-exp | findings | support-exp | format | writing
# 写作阶段的 figure / plot / table 属 writing 下的子任务，也可在 gates 中单独记 stage: figure / plot / table；可选的宣传片记 stage: video
gates:            # 每过一个门追加一条
  - stage: converge
    passed: 2026-11-12
    evidence: Research/convergence.md
    status: active  # 回退后受影响的记录保留并标为 superseded
decisions:        # 人的决定，原话或要点
  - date: 2026-11-12
    stage: topic
    decision: 勾选 T2、T4、T5
pending:          # 等人拍板的事项
  - "确认是否按 pilot-02 的结果调整 T4（Experiment/pilot/pilot-02/PILOT.md）"
rollbacks:        # 回退记录，见 rollback.md
  - date: ...
    from: main-exp
    to: pilot
    reason: ...
```

恢复旧项目时，缺少 `status` 不表示可以直接复用：先核对回退记录及当前输入和证据版本。`decisions` 同样保留历史，失效决定标为 `superseded` 并注明原因；只有对当前版本仍有效的决定才能解除等待。
