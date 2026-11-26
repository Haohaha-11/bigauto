---
name: ba-deepread
description: "BigAuto 第二次精读：对收敛后的候选做更贴切的调研，产出差异表、最可能被拿来质疑我们的论文、领域叙事和 proposal。Use when the user says 精读、和最接近的工作差在哪、领域叙事、写 proposal, or after ba-converge."
---

# ba-deepread：第二次精读

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「第二次精读」：第二次调研应该更贴切，读完基本决定选题。缺陷是没说读完该产出什么。

## 产出（读要获得什么）

1. **差异表**：我们和最接近的几篇差在哪。
2. **质疑来源**：审稿人最可能拿哪篇来质疑我们，以及他会怎么说。
3. **领域叙事**：领域在往哪走、缺什么、我们处在哪里。
4. **空白与 proposal**：找到空白，产出一份人类能看明白、有说服力的故事和 proposal。

## 步骤

1. 按 `Research/convergence.md` 和人的确认逐个处理候选。用 `aris:research-lit` 做聚焦检索，全文精读最接近的 5–10 篇并用 `aris:wiki-enrich` 补全 wiki 页面，标明正文证据所在章节或页码。全文拿不到时保留已核验元数据和缺口，不把摘要阅读记为全文精读，不填写未经读取的方法细节或页码；该论文不计入全文精读数量。用 `tools/paper_pool.py search` 查主要会议中同一研究方向的 Oral/Spotlight 作参照，质量信号按各会议和年份解释。
2. **差异表**：按候选编号组织。行 = 最接近的工作，列 = 问题设定 / 方法机制 / 评测与指标 / 结论 / 我们的不同。每格引用 wiki 页面。某个候选全文精读不足五篇时，记录缺口并继续查找。
3. **质疑来源**：在全新上下文里扮演审稿人，只给 proposal 草稿和差异表，让它点名最能威胁我们的论文并写一段质疑（做法参考 `aris:kill-argument` 的攻击备忘录）。
4. **领域叙事**：按 `ccfa:ccf-paper-writer` 的 `references/storyline-blueprint.md` 写领域起点 → 缺口 → 张力 → 问题 → 洞见。叙事讲领域，不讲本文。
5. **proposal**：调用 `aris:research-refine` 迭代打磨（输出 `refine-logs/FINAL_PROPOSAL.md`），再按模板压成 `Research/proposal.md`：问题、空白、洞见、机制、要验证的核心 claim、预实验计划（交给 ba-pilot）、预期的 Fig.1。
6. 停下来让人确认 proposal 和领域叙事。

## 产物

`Research/deepread.md`（差异表、质疑来源、领域叙事）与 `Research/proposal.md`。模板在 `templates/project/Research/`。

## 过门

- 四项产出齐全，每个拟进预实验候选的差异表 ≥5 行且每格有出处；
- 质疑来源点名到具体论文；
- proposal 能让没参与的人读懂"为什么做、为什么现在、和别人有什么不同"。
