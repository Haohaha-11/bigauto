# 写作与图表测试报告

本轮针对最新开发副本 321b103 做工具回归与规则检查。真实执行了 Python、Git Bash 和本地合成 PDF/PNG 的测试；生图后端使用模拟 CLI。没有调用付费生图、没有重新生成真实研究论文，也没有把模拟输入的结果当作科研结论。

## 1. 格式与模板（ba-format）

**这一部分做啥？** 确保论文使用目标会议/期刊的正确模板，编译、页数、匿名和引用格式都符合要求。

**输入和预期输出？** 输入是会议年份、track、官方作者指南及稿件；输出是 `Writing/paper/VENUE.md`、可编译稿件和投稿检查记录。

**测试发现什么？** 读取 skill 和模板交接后，规则已要求核对当年官方来源、记录日期，并把统计要求交给实验阶段读取。本轮没有指定新的目标 venue 和完整稿件，无法重新判定某篇稿件已符合当年投稿要求。共享的 PDF 图检发现两个实际漏洞：只查左右边缘，漏掉上下越界；普通矢量 PDF 图若没有透明分组，可能不被识别。

**怎么修？** `tools/fig_qa.py` 增加上下边界检查，并识别普通顶层 Form XObject 的边界，再转换到页面坐标检查字号。

**修复后的结果？** 上下被截掉的合成图都会失败；普通矢量图的 6pt 标签可以检出，不能冒充合格的 8pt 图。缺一张图的稿件会失败，两张图都能列出，第 7 页仍会进入联系表。本轮未重跑官方模板下载、匿名检查和 LaTeX 整稿编译，不能据此宣称正式投稿就绪。

证据：`repo/tools/fig_qa.py`、`repo/tests/test_visual_regressions.py`、`reports/writing-visuals-final.log`。

## 2. 写作（ba-writing）

**这一部分做啥？** 把已有证据写成故事线、大纲和正文，去掉空泛自夸或防御性措辞，同时保留真实负结果和范围。

**输入和预期输出？** 输入是精读、proposal、实验 findings、用户选定故事线和 TeX 正文；输出是 `Writing/STORYLINE.md` 与正文，数字和引用可追溯，文字扫描报告可解释。

**测试发现什么？** 扫描器把 `\citep[see][p. 2]{novel}` 里的引用键、`\includegraphics[width=...]{robust/novel.pdf}` 里的图片路径，以及链接 URL 当作正文，造成“文章用了禁词”的误报。

**怎么修？** `tools/prose_scan.py` 支持引用/图片命令的可选参数，去掉非正文的链接目标；保留链接显示文字，真正写在正文里的 novel 仍会被检查。

**修复后的结果？** 引用键和文件名不再误报；链接文字中的实际问题仍能被发现。嵌套章节仍能展开，循环引用会报清楚的错误并退出。故事线和图表计划模板经检查仍包含人工选择、贡献到 finding 的指向。本轮没有做整篇文章写作质量的模型对照，不能声称文字质量已得到量化提升。

证据：`repo/tools/prose_scan.py`；修前 `reports/writing-visuals-before.log`，修后 `reports/writing-visuals-final.log`。

## 3. 非数据图（ba-figure）

**这一部分做啥？** 根据当前项目和选定参考图，生成方法图/头图，检查语义，再交付 PDF 和可编辑文件。

**输入和预期输出？** 输入是当前项目内容、参考图片和 prompt；批处理期望得到 3 张可打开的 PNG，失败能续跑、旧图和日志留档。完整 skill 还要求 PDF/PPTX 和语义复核。

**测试发现什么？** 三个文本文件只要叫 candidate-1/2/3.png，旧批处理就会报告生成成功；已经盖过成功戳的图片即使后来损坏，也会跳过重生成；prompt 改了会备份旧图但覆盖旧日志。图库还有两个问题：不同论文的同名图片串用缓存；ID 写错仍以成功状态退出。

**怎么修？** 批处理用已有图像依赖 Pillow 验证并解码 PNG，损坏缓存不会再跳过，旧 run.log 随旧图一起备份。明确支持 `PYTHON_BIN` 选择 Python。图库按源路径哈希区分缓存；未知 ID 返回失败。

**修复后的结果？** 文本冒充 PNG 会失败且不写成功戳；缺图和 CLI 失败也不会写成功戳；修好后可续跑。有效图片在输入没变时只调用一次；改参考图会重新生成并保留旧产物；损坏缓存会重新生成；同名但不同来源的图片各自下载，未知 ID 不再假成功。透明图片裁边和空白图片拒绝行为原本正常，本轮保留。切换项目时重新找参考的原规则保留；参考更换的实际缓存失效已测试。

证据：`repo/tools/imagegen_batch.sh`、`repo/tools/gallery.py`、`repo/skills/ba-figure/SKILL.md`、`repo/tests/test_visual_batch.py`；`reports/writing-batch-before.log`、`reports/writing-batch-after.log`、`reports/writing-visuals-final.log`。

范围：这些证明文件验证、输入变化和故障恢复正确；模拟 CLI 没有生成新科研插图，因此不能证明生图审美、科研语义或 PPTX 重建效果已提高。

## 4. 数据图（ba-plot）

**这一部分做啥？** 把真实结果文件画成能解释对比、趋势或失效边界的图，保留生成脚本。

**输入和预期输出？** 输入是 `Experiment/` 的结果、finding 和参考风格；输出是可重画的 `build.py`、入稿图与说明设定的 caption。

**测试发现什么？** 规则先允许“至少两个条件”的对比，又强制“只有一条曲线的图合并或进附录”。一条跨多个上下文长度的曲线完全可能展示主 finding 的拐点，这条硬限制会把有意义的主图挤走。共享 PDF 检查还存在前述越界和矢量漏检。

**怎么修？** 去掉按曲线条数决定正文/附录的限制，按 finding 和条件对比决定。该调整以需求文档的“趋势和边界”“每图存在的意义”为依据，并经过主 agent 独立情景复核。

**修复后的结果？** 规则现在允许有证据意义的单曲线趋势主图，不要求为了凑数增加无关曲线。已有数据来源、重画脚本和 caption 要求保持；小字号、图数和裁切的共享检查有运行测试。这里的单曲线改动是规则与情景检查，不是新数据实验或独立模型 A/B 测试。

证据：`repo/skills/ba-plot/SKILL.md`、`repo/tools/fig_qa.py`、`reports/writing-visuals-final.log`。

## 5. 表格（ba-table）

**这一部分做啥？** 决定哪些数字放主表、哪些进附录，并从结果文件生成版式一致的表格。

**输入和预期输出？** 输入是已选正文 finding、实验结果和故事线；输出是图表计划、表生成脚本与 booktabs TeX，正文与表的数字一致。

**测试发现什么？** 静态检查中，skill 已要求脚本生成、不手抄数字、主表对应正文 finding、统一单位和最优标记；`FIGURE_PLAN.md` 的表部分保留 finding、正文/附录和生成脚本字段。本轮未发现能够用该源码中的通用表格工具复现的 bug，因为仓库没有通用表格生成器，实际生成器由研究项目提供。

**怎么修？** 不做无证据改动，没有修改 ba-table 和模板。

**修复后的结果？** 交接规则和模板一致；仅完成规则及引用检查。未用新真实结果生成表格、未做新稿件表格视觉检查，不能写成“表格生成端到端已通过”。

证据：`repo/skills/ba-table/SKILL.md`、`repo/templates/project/Writing/FIGURE_PLAN.md`、`reports/writing-visuals-refs.log`。

## 运行方式与日志

```text
python -m unittest discover -s tests -p "test_visual_*.py" -v
python tools/check_refs.py
python -X utf8 <skill-creator>/scripts/quick_validate.py skills/ba-figure
python -X utf8 <skill-creator>/scripts/quick_validate.py skills/ba-plot
```

PNG/PDF 是测试构造的几何图和色块；图库网络返回被本地替身代替；批处理是本地替身 CLI。未下载或传播研究数据。修前 12 项工具测试有 6 项失败，5 项批处理测试有 3 项失败；随后增加的矢量字体检查又发现普通矢量嵌图漏检。本报告描述的是这些具体行为，不能把同一问题的多个案例数当作独立 bug 数。

最终结果：19 项行为测试全部通过（14.365 秒）；引用检查 25 份文件、0 处缺失；修改的 ba-figure 和 ba-plot 均通过 UTF-8 模式 skill 格式校验。
