---
name: bigauto
description: "BigAuto 总控：从选题到投稿的研究流程编排。Use when the user says bigauto、开一个新研究项目、从选题开始做、按 BigAuto 流程走、现在该做哪一步、回退到选题/预实验, or asks for the status of a BigAuto project. Routes each stage to its ba-* skill, keeps bigauto.yaml, and stops at the human decision points."
---

# BigAuto 总控

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

BigAuto 不重写已有的 auto-research 工具。每个环节交给目前最好的上游 skill（ARIS、CCFA、HERO、PaperBanana、FigMirror 等，见 `third_party/`），BigAuto 只做三件事：

1. **环节之间的产物契约**：每个环节在项目三大文件夹里留下固定的文件，下一环节只读这些文件。
2. **飞书需求里点名、上游没有做的规则**：收敛标准、主实验的"展开门"、findings 三段式、回退规则、制图流程（来源：`docs/problems.md`）。
3. **人的决策点**：到这些点就停下来，把选项和证据摆给人，人拍板后再往下走。

## 先读

- `references/stage-map.md`：每个环节 → ba-* skill → 上游 skill → 产物 → 过门条件 → 人的决策点。
- `references/project-layout.md`：项目三大文件夹（Research / Experiment / Writing）和 `bigauto.yaml`。
- `references/rollback.md`：什么情况允许退回到哪一步。
- 写作、画图、视频用同一套做法：先找同类怎么做，再对比特征，然后提出 2–3 个方向和故事，人选定后才动手。只改一处小问题时直接改。
- 贯穿全程的两条约束：
  - 反过度防御：`third_party/hero/RULES.md`（实验与代码），`third_party/anti-defensive-writing/skills/anti-defensive-writing/SKILL.md`（写作）。
  - 执行者不给自己打分：评审、查新、排序交给另一个模型或全新上下文（`third_party/aris/skills/shared-references/reviewer-independence.md`）。

## 环节顺序

```
选题和调研   ba-topic → ba-survey（贯穿）→ ba-converge → ba-deepread
实验         ba-pilot → ba-main-exp → ba-findings → ba-support-exp
写作和图表   ba-format（先定模板）· ba-writing（预实验后即可开始）· ba-figure · ba-plot · ba-table
宣传（可选） ba-video（宣传片、video demo，可单独使用）
贯穿         ba-robust（长任务、续跑、远程机器）
```

写作不等实验做完：预实验过门后就开 `Writing/STORYLINE.md`，主实验和 findings 回来再更新。

## 工作方式

1. 读 `bigauto.yaml`（没有就用 `templates/project/` 初始化，见 project-layout）。确认当前环节、上一个已过的门、待人拍板的事项。
2. 续跑时先检查 `pending`。当前任务依赖待拍板事项时，展示对应产物和所需决定。用户已明确拍板时，将决定和证据写入 `decisions`，移除对应等待项，再继续。用户指定环节时，按对应 ba-* skill 检查所需产物与决定。
3. 每个环节结束时：
   - 产物写到固定路径；
   - 对照该环节的过门条件逐条给出"满足 / 不满足 + 证据路径"；
   - 证据齐全时写入 `gates`。本轮恢复只复用仍对应当前候选、proposal 和产物版本的有效过门记录；已回退作废、证据缺失或输入已变更的记录仅供追溯。
   - 有人的决策点时，把问题和对应产物路径写进 `pending`，`stage` 留在当前环节。人拍板后更新下一环节，并保留先前的 `decisions`。
4. 结果推翻了前面的结论时，按 `references/rollback.md` 提议回退，人确认后再退。
5. 长任务、远程实验、会话中断，按 `ba-robust` 处理；不要靠记忆续跑，从磁盘状态续跑。

## 人的决策点（到了就停）

| 环节 | 人决定什么 |
|---|---|
| ba-topic | 勾选进入调研的候选 |
| ba-converge | 确认收敛结果（保留 2–3 个跑预实验） |
| ba-deepread | 确认 proposal 和领域叙事 |
| ba-pilot | 预实验后定题，或调整 proposal |
| ba-main-exp | 是否做统计检验类实验（默认不做） |
| ba-findings | 哪些 finding 进正文 |
| ba-writing | 故事线定稿（大纲、intro 主线） |
| ba-figure | 选定头图/主图风格 |
| ba-video（可选） | 受众与参考片、素材范围、立意与全文文案、样片 |
| 任意环节 | 回退 |

## 不做的事

- 不替人做上面这些决定；不在没有证据路径的情况下宣布过门。
- 不把整轮重复、换抽样重拟合、堆显著性检验放进主实验家族（见 ba-main-exp）。
- 不在一个环节里重写上游 skill 已有的流程；直接调用它，只补 BigAuto 的契约和门。
