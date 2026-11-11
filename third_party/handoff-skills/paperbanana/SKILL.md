---
name: paperbanana
description: 为论文新增或改进示意图、架构图、流程图和概念图；使用本地 PaperBanana 参考图与 Retriever/Planner/Stylist/Critic 方法，由 Codex 内置 image_gen 生图并视觉自检。数据坐标图使用本地 matplotlib，禁止生成实验数值。
---

# 给 Codex 的快速调用示例

用户可直接说：
> 读取 `/root/haojiang/_tools/paperbanana_skill/SKILL.md` 并执行。根据 `/path/method.md` 的方法及 `/path/caption.txt` 的原始图注，画双栏架构图，保存到 `/path/figures/method.png`，附 NOTES.md。只用内置 image_gen，不用任何 API key。

先用 shell（本会话对应 `exec_command`）运行：
```bash
cd /root/haojiang/_tools/paperbanana_skill
python3 retrieve_refs.py --query "multi-agent pipeline architecture" --topk 3 --copy-to /path/figures/refs
# 若任务是已有数据的坐标图：
python3 render_plot.py --spec /path/plot.spec.json
# 即刻可跑的本地例子：
python3 render_plot.py --spec examples/*.spec.json
```
本目录是按路径读取的 skill，不依赖全局安装。后续会话先读本文件即可；不要假定未安装时 `$paperbanana` 已被全局发现。所有脚本路径可相对于本文件解析，运行不要求特定 cwd。

## 适用范围与边界

用于论文示意图/架构图/流程图/概念图的新建和改进。数据图（坐标图、实验结果、误差棒等）优先走 `render_plot.py` 的 matplotlib 路线；**绝不让 image_gen 生成实验结果图或编造数据**。没有数据就请求原始数据，不能补数。复杂公式、精确排版或文字始终错误时退化为本地 matplotlib patches/text 或 SVG/PDF 矢量绘制。

**不得改变科学内容**：公式、数字、模块名必须逐项与方法及图注原文一致；不得加入作者没写的模块、关系、训练阶段或结论。参考图只能借鉴视觉风格，不能当作目标方法的科学依据。若原文存在矛盾，先记录并向作者核实，不能自行修正科学事实。

本地依赖：相邻只读仓库 `../PaperBanana`，参考索引 `data/PaperBananaBench/diagram/ref.json`，已有 `.venv`。脚本不会联网、不会导入原 API agents；`render_plot.py` 在系统 Python 缺 matplotlib 时自动重启到该 `.venv/bin/python`。不得申请 key、调用 SDK/API/CLI 出图或尝试 Google/OpenRouter/OpenAI 网络生图接口。内置 image_gen 是会话工具，不是 Python 函数或 shell 命令；工具不可用时明确报告，改走已授权的本地矢量路线。

## 完整工作流（同一 Codex 会话执行）

1. **内容契约 / Planner 输入。** 用 shell 读取论文方法与图注原文，记录文件、章节、引用位置。用一句话写“这张图要传达什么”。建立精确标签白名单、模块数量、公式/数字及其原文出处、逐条有向边表（起点、终点、语义、实线/虚线）。缺少实质输入时先索取，不凭想象填空。图注留在图外。
2. **Retriever。** 提炼领域词与结构词，运行 `retrieve_refs.py --query "领域 + pipeline/architecture 等" --topk 5 --copy-to <输出目录>/refs`，保存 stdout 为 `refs.json`。默认本地关键词重叠 + IDF 权重 + 小领域词表，无 embedding，无联网。返回完整原始图注、本地绝对路径、标题与标题来源；标题由数据集 PDF 文件名推导，不能冒称完整书目核验。逐张用 `view_image(path=...)` 看 3–5 张，记录版式、配色、连线风格和哪些不采用。低相关或不足 3 张时改关键词再检索，不用无关图凑数。
3. **Planner → Stylist。** 读取 [上游四角色提示词](references/paperbanana_prompts.md) 的对应段落，把“方法+图注→详细语义结构→风格精修→对图批评”的方法应用在当前会话。上游建议的 3D/卡通不适用于本任务。冻结标签和边表，再写完整生图 prompt：画布比例/目标像素、四周留白比例、每种颜色 hex、字体风格、**每一个图中文字标签的精确拼写**、箭头方向/类型、模块数量、布局位置。颜色只作辅助，不能替代文字/线型语义。参考通用模板如下。
4. **Visualizer = 内置 image_gen。** 调用 3 次，每次 1 张，得到 3 个候选；只改变布局/配色等外观，不改变内容契约。新图只传 `prompt`，不传不存在的 `size`、`n`、`output_path` 参数；比例/像素写在 prompt 中，但必须实测。工具名按当前暴露的 schema 调用；本会话可用 `tools.image_gen__imagegen({prompt: ...})`，其返回 `output_hint` 给出路径。生成后调用 `generatedImage(result)`。不要把完整 base64 打印到日志。记录每次 prompt、耗时、原始路径；不要用“将要生成”代替实际工具调用。
5. **Critic / 逐张自检。** 对每个候选调用 `view_image`，对照原文和白名单检查：
   - 文字是否逐字一致，尤其大小写、下划线、上下标、公式、数字；有无乱码、漏字或多余文字？
   - 模块数量、箭头起止/方向及虚实语义是否正确？有无漏边、多边或视觉歧义？
   - 有无原文之外的内容、多余装饰、机器人图标、渐变玻璃质感、阴影/3D？应为扁平、细线、充分留白。
   - 原始像素尺寸/比例是否达标？目标长边 ≥1600px；不能只相信 prompt 或 DPI 元数据，插值放大不增加真实细节。
   - 缩到单栏 84mm 后每个标签是否仍可辨认？可生成约 318px 宽（96dpi）和 992px 宽（300dpi）的预览，用 `view_image` 查看；这只是屏幕近似，最后按实际出版宽度检查/打印。目标 8–9pt，不够时简化布局、改 1:1 或改双栏，不能删掉科学内容。
6. **有界修正。** 把具体失败写入 NOTES（如“虚线箭头反向，应从 Critic 指向 image_gen”），重写 prompt 后重新调用 image_gen，再 `view_image`。最多 3 轮（初始 3 候选为第 1 轮，之后每轮只重生成待修正候选，总调用上限 9 张）。首次合格可停止修正。三轮后文字/语义仍不合格，明确淘汰并使用 matplotlib/矢量绘制，逐标签、逐边确定性实现；不得把有错的生成图当作可发表成品。编辑已有图先 `view_image`，随后按工具 schema 使用 `referenced_image_paths`，不能同时设置 `num_last_images_to_include`。
7. **交付。** 选最合格候选，shell 将工具返回的真实文件复制到调用方指定路径，保留原始文件；写同目录 `NOTES.md`：内容依据、精确 prompt、参考图路径/图注/标题及采用理由、所有候选/修正/淘汰原因、文字与边检查、实际分辨率/比例、84mm 检查、最终路径和限制。不要盲选 generated_images 中“最新文件”；按本次工具返回路径复制。若工具只返回图像数据而未落盘，按返回内容解码保存，不能编造路径。

## 生图模板

```text
Use case: infographic-diagram.
Scientific source: [方法和图注的原文范围]. Communication goal: [一句话].
Canvas: [16:9 / 3:2 / 1:1], requested [2048x1152 等] pixels; white #FFFFFF;
outer margins [7%]. Flat academic line art, no title/caption inside image.
Exactly [N] modules: [模块、位置、尺寸关系].
Text whitelist (verbatim; no other text): ["标签1", "标签2", ...].
Typography: legible Helvetica-like sans serif, consistent size, final 8–9pt.
Edges: [逐条 source -> target, 实/虚线及箭头方向/语义].
Palette: text #243447, arrows #475569, outlines [各模块 hex].
Pure white module interiors; colored thin outlines; generous whitespace.
No gradients, glass, texture, shadows, 3D, icons, decorations or extra modules.
Preserve all labels, quantities, formulas and directed edges exactly.
```
真实通过标签/边自检的完整版本见 [workflow.spec.json](examples/diagram/workflow.spec.json) 的 `prompt`。简单少字、白底彩色边框更稳定；内置工具不保证精确像素/hex。

## 尺寸、数据图与资源

示意图通常 16:9 或 3:2，长边 ≥1600px。单栏 84mm 建议 1:1，双栏 170mm 建议 16:9，均留足边距；目标期刊的实际栏宽优先，见 [fig_conventions.md](fig_conventions.md)。1600px 是工作流下限，不保证满足纯线稿 1000dpi 投稿规范；需要时输出真矢量。

数据图：参照 [plot_spec.md](references/plot_spec.md) 和 [可运行示例](examples/linear.spec.json)。只绘制输入 `series`；坐标单位必填、非负数据 y 轴从 0 开始，有负值时包括 0 和全部数据/误差区间；误差棒必须有来源与含义。整数刻度不等于把小数数据取整，必要时由作者指定更合适的单位。PDF 为数据图主要投稿格式，PNG 用于检查。

[SMOKE_REPORT.md](SMOKE_REPORT.md) 记录工具实测、耗时、有效 prompt 和限制；[示例检查记录](examples/diagram/NOTES.md) 展示 Critic 的实际判断。
