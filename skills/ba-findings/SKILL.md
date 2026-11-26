---
name: ba-findings
description: "BigAuto findings：把实验结果提炼成值得展示的 findings，每条是一句话结论 + 支撑证据 + 适用边界，并标出哪些进正文。Use when the user says 总结发现、findings、结果说明了什么、哪些放正文, or after a batch of ba-main-exp results."
---

# ba-findings：形成 findings

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「Findings」：根据实验结果形成值得展示的 findings，到这里文章的坚硬骨架应该都有了。缺陷：AI 只会报数，不会把结果提炼成"一句话结论 + 支撑证据 + 适用边界"，也分不清哪个值得放进正文。

## 每条 finding 的格式（`Experiment/FINDINGS.md`）

```
### F<n>：<一句话结论，讲方向和含义，不堆数字>
- 证据：<EXP_CARD / 结果文件路径>；<对应的图或表>
- 适用边界：<在什么设定下成立，在哪里失效或未测>
- 新在哪里：<相对 Research/deepread.md 差异表中的哪一行>
- 位置：正文 / 附录 / 不用   （人决定）
- 状态：result-to-claim 判定 yes / partial / no（评审者）
```

## 步骤

1. 汇总 `Experiment/main/*/EXP_CARD.md` 的结果；用 `aris:analyze-results` 做横向比较。
2. 对每个候选结论跑 `aris:result-to-claim`：由另一个模型判断结果支持什么、不支持什么、还缺什么证据。判定为 partial / no 的，要么回 ba-main-exp 补展开，要么收窄结论。
3. 按格式写 FINDINGS.md。一句话结论讲"领域因此知道了什么"，数字留给图表。
4. **分级**：对每条给出"放正文 / 放附录"的建议和理由。建议依据：是否直接回答 proposal 的核心问题、是否撑得起一张图、是否和 deepread 的差异表对上。
5. 需要审计实验本身时（评测代码、指标归一化）先跑 `aris:experiment-audit`。
6. 停下来让人决定哪些进正文。进正文的 finding 会成为 ba-writing 贡献点和 ba-figure / ba-plot 的输入（`Writing/FIGURE_PLAN.md`）。

## 过门

- 每条 finding 三段齐全（结论、证据路径、边界）；
- 每条都有 result-to-claim 的判定和评审者身份；
- 进入正文的当前版本须获 yes；partial / no 只保留为待修订候选，补证据或收窄后重新评审，不能把旧版判定套到改写后的结论；
- 人标注了正文 / 附录。
