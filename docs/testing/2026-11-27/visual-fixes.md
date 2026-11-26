# 写作与图检修复：外部意见核实结果

日期：2026-11-27。基线：原开发仓库 `bigauto-figure-update` 的 `fd0dbd5`。本报告由本机实现 agent 编写；外部 Kimi K3 只提供了源码审查意见，没有替本机执行这些测试。本轮未调用任何模型 API。

## 写作扫描：保留真实负结果，避免为了过检查删证据（Kimi F5，已证实）

**做啥？** 扫描稿件中的禁用词和可能的防御语句，帮助写作者检查表述。

**输入和预期输出？** 输入是 TeX 稿件。测试稿有三段超过 40 词的实验结果，每段末句都是 `The effect does not transfer to low-resource settings.`，并且没有禁用词。这类句子描述实验失效条件，预期应提示复核，不能仅因出现三次就阻止交付。

**测试发现的问题？** 修复前返回码为 1，输出 `paragraphs ending with a limitation/negation: 3 of 3`。原因是把所有段末否定句都计入最多 2 处的硬限额。外部 F5 描述的冲突已真实复现。

**怎么修？** `tools/prose_scan.py` 的防御句式和段末否定句改为显式的 `REVIEW CANDIDATE`，列出候选文本。`--check` 继续拦截现有禁用词，但不再用否定句个数直接判失败。没有加入“带数字就一定是真边界”之类的正则白名单。`ba-writing` 明确要求人工或独立评审对照 finding 与证据判断，清理无信息免责，保留真实负结果和适用边界。

**修复后的结果？** 同一份三段稿件返回 0，并继续报告 3 个段末待复核候选。`does not imply a universal guarantee` 这类可能的免责句仍可见，不能悄悄略过。正文中的实际禁用词测试仍返回失败；引用键、URL 排除和循环 include 错误测试仍正常。

证据：`visual-before.log`、`visual-after.log`；测试 `test_prose_real_negative_results_are_review_candidates_not_failures`、`test_prose_potential_disclaimer_remains_visible_for_review`、既有 `test_prose_nested_include_and_real_word`。

## PDF 图检：大图不应凭空消失（主 agent 实测补查，已证实）

**做啥？** 找到论文中的嵌图，检查可提取文字的字号、图宽、图数和页面边界。

**输入和预期输出？** 输入是 600pt 宽页面，在 x=10..590 处嵌入 580pt 宽图。预期至少检出 1 张图，并按边缘距离规则报告风险；另构造同尺寸矢量 Form 图作对照。

**测试发现的问题？** 修复前 PNG 和矢量图都被 `sizeable` 的“宽度小于页面 95%”过滤掉，`--check` 输出 `figures: []`、`fails: []` 并返回 0。没有传预期图数时，就造成漏检误通过。

**怎么修？** 对明确的嵌入图片和 Form 图，取消 95% 页面尺寸上限；保留未结构化 drawing cluster 的启发式尺寸过滤。增加 `--margin-pt`，默认仍为 20pt，必须是有限非负数。边缘距离不足仍是失败，不自动降级成提示；真正超出页面范围单独判失败，即使 `--margin-pt 0` 也不能绕过。报告里记录采用的 margin 值。

**修复后的结果？** 两类 580pt 宽图都检出 1 张，默认 20pt 门限失败。明确使用 10pt 门限时，距两边各 10pt 的图通过，并仍保留图的记录。x=-10 的真实越界图在门限为 0 时仍失败。NaN、无穷大和负门限均以参数错误拒绝。已有上下裁切、小字号矢量图、图数不足测试继续通过。

证据：主 agent 的 `owner-probes-before.json`；本分支 `visual-before.log`、`visual-after.log`；测试 `test_fig_qa_wide_image_is_detected_and_default_margin_fails`、`test_fig_qa_wide_vector_is_detected`、`test_fig_qa_margin_is_configurable_without_ignoring_image`、`test_fig_qa_zero_margin_still_rejects_real_clipping`。

## 外部 F4 哪些没有照收

- “双栏图距页面边缘 20pt 以内通常正常”没有提供模板证据，本轮不据此改变默认门限。可配置是为了按实际版面设置阈值，不代表已验证 IEEE/ACM 的具体排版规则。
- “检出 4 张图也能通过 `--expect-figures 6`”与源码及真实测试不符。新增反例在修复前已经返回失败并写明 `found 4 figures, expected 6`，该逻辑未更改。
- 原 `ba-table` 从未声称 `fig_qa` 覆盖表格。本轮只补了一句覆盖范围说明：表格数字由 claim audit 核对，字号、宽度和裁切需在编译后对照渲染页面检查；没有添加新的表识别器。

## 验证范围与结果

- 运行命令：`python -m unittest discover -s tests -p test_visual_regressions.py -v`。
- 修前日志：22 项测试中 6 项失败。这包括真实反例和新增接口/提示要求，并不等于 6 个独立缺陷。
- 修后日志：22 项全部通过，20.699 秒。
- `python tools/check_refs.py`：25 份文件，0 处缺失。
- `ba-writing`、`ba-table` 的 skill 格式校验均通过（Python UTF-8 模式）。
- 只修改约定的五个文件：`tools/prose_scan.py`、`tools/fig_qa.py`、`skills/ba-writing/SKILL.md`、`skills/ba-table/SKILL.md`、`tests/test_visual_regressions.py`。

图检使用本机构造的 PNG/PDF，不是新增真实会议模板测试；仍未覆盖所有 LaTeX 图对象形态或整稿视觉审美。文字候选提示不是自动语义审稿，真实负结果和免责语句的区分仍需结合证据复核。
