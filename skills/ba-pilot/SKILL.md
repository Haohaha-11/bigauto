---
name: ba-pilot
description: "BigAuto 预实验：选题基本确定后做 solid 且保留的小实验，用来调整选题、支撑 motivation、确定 Fig.1，并像人一样分析结果。Use when the user says 预实验、pilot、先跑个小实验看看、验证一下这个想法, or after ba-converge / ba-deepread."
---

# ba-pilot：预实验

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「预实验」：预实验同时决定三件事：选题的调整；论文 Motivation 或 claim 的依据（用实验说话）；第一张图要展示的内容重点。预实验完了之后，选题就确定了。

**"solid"的定义**：能复算（有脚本、数据冻结）；跑之前先写下预期；要能否定这个题。

**要避免的毛病**：把预实验做成"跑通了"的演示，只会确认，不会分析、确定和否定（或者说调整 proposal）。关键是像人类一样，要有分析预实验结果的能力。

## 步骤

1. **先写协议，再跑**：在 `Experiment/pilot/<id>/PILOT.md`（模板 `templates/project/Experiment/pilot/PILOT.md`）写下：
   - 要检验的 claim（来自 `Research/proposal.md`）；
   - 预期结果，以及**什么结果会否定这个题**（具体数字或现象）；
   - 数据、指标、对照、种子、规模上限；
   - 这张图如果成立，Fig.1 画什么。
   开跑前冻结协议部分，保存 Git 提交号或带时间戳的协议快照。需要改动已冻结的协议时另起一个 pilot id。
2. **执行**：用 `aris:experiment-bridge` 实现并运行，规模只到能看出现象为止。设计细节可参考 `ccfa:ccf-experiment-designer`。长任务、远程机器按 ba-robust。数据和脚本冻结在 `Experiment/pilot/<id>/`。
3. **分析（这一步是重点）**：
   - 先对照事先写下的预期和否定标准，给出结论：支持 / 否定 / 现象存在但机制不同 / 看不出。
   - 再像人一样往下问：效应有多大？在哪些条件下出现、哪些条件下消失？有没有更简单的解释？它对 proposal 意味着什么调整？
   - 用 `aris:analyze-results` 出对比表，用 `aris:result-to-claim` 让另一个模型判断结果支持哪些 claim、不支持哪些。
4. 在同一份 `PILOT.md` 的"结果与分析"和"对 proposal 的建议"两节追加分析，保留已冻结的协议及其记录，并画出 Fig.1 的草图（数据图走 ba-plot）。
5. 停下来让人决定：定题、调整 proposal，还是按 `skills/bigauto/references/rollback.md` 回退。

## 过门

- PILOT.md 的协议部分早于结果，且包含否定标准；
- 数据与脚本冻结，另一个人可以一条命令复算；
- 有对照预期的结论和至少一条"对 proposal 的调整建议"（包括"不调整"及理由）；
- 有 Fig.1 草图。

## 之后

预实验后按 ba-converge 第 5 条重新排序。定题后：proposal 定稿、开 `Writing/STORYLINE.md`（写作从这里开始，见 ba-writing）、进入 ba-main-exp。
