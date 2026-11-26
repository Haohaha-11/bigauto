---
name: ba-support-exp
description: "BigAuto 补充实验：先模拟审稿列出最可能的反驳，每条反驳要么补一个实验、要么改稿；验证不了就改稿。Use when the user says 补充实验、审稿人会问什么、堵漏洞、模拟审稿、rebuttal 预演, or before submission."
---

# ba-support-exp：补充实验（针对反驳来设计）

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「补充实验」：为了发文和增强说服力，再补充实验，支持文章的 claim 和 findings，到这里文章的骨架完成。做法：**针对反驳来设计**。先模拟审稿，列出最可能的反驳；每条反驳要么补一个实验，要么改稿。"验证不了就改稿"这条原则放在这里。

从 ba-main-exp 移出来的防御性实验（整轮重复、换抽样重拟合、显著性检验）也在这里，同样必须对应一条具体反驳。

## 步骤

1. **模拟审稿**（全新上下文，执行者不参与）：
   - `aris:kill-argument`：最强的 200 字拒稿论证 + 独立裁决，逐条标出仍未解决的攻击点；
   - 需要按会议审稿表打分时，参考 `third_party/ai-scientist-v2/ai_scientist/perform_llm_review.py` 的 NeurIPS 审稿表和 few-shot 审稿样例，或 `ccfa:ccf-paper-reviewer`；
   - 输入：当前稿件（或 STORYLINE + FINDINGS + 图表）与 `Research/deepread.md` 的质疑来源。
2. **反驳矩阵** `Experiment/support/REBUTTAL_MATRIX.md`（模板在 `templates/project/Experiment/support/`）：每行一条反驳 → 出现概率 → 处理方式（补实验 / 改稿 / 已有证据回应）→ 对应文件。
3. **补实验**：只为矩阵里的反驳做；每个实验写明它回应哪一行。执行同 ba-main-exp 的运行层。
   显著性等统计检验在补充阶段也要有人主动同意，并在矩阵记录 `bigauto.yaml` decision；审稿反驳、期刊要求或“补充实验”标签都不能替代授权。未同意时可先处理其它反驳。
4. **改稿**：补不了或验证不了的，改 claim 的范围或措辞（收窄、改成观察性表述、移到局限），交给 ba-writing；不留悬着的说法。
5. 处理完再跑一轮 `aris:kill-argument`，确认高概率反驳都已关闭。

## 过门

- 反驳矩阵里每条高概率反驳都有处理结果和对应文件；
- 每个补充实验都指向矩阵中的一行；
- 第二轮模拟审稿没有新的高概率致命攻击。
