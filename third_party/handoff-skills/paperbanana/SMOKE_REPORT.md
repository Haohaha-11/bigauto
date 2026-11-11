# Smoke report

日期：2026-11-02 UTC。本次在远程机器真实执行；未申请/读取 API key，未调用 Google/OpenRouter/OpenAI 生图 API；仅 Codex 内置 image_gen 生成示意图、本地 matplotlib 绘数据图。出版社官方网页仅用于核实尺寸规范。

## 内置工具与路径

本会话调用方式（不是 shell 命令，也不是可在普通 Python 中执行的 API）：
```javascript
// functions.exec；长调用用工具规定的 yield_time_ms，返回运行 cell 后再 wait
const result = await tools.image_gen__imagegen({prompt: "完整prompt"});
text(result.output_hint); // 不打印 image_url 中的巨大base64
 generatedImage(result);
```
新图不传 referenced_image_paths / num_last_images_to_include。修改已有图先 view_image，按当前工具 schema 调用。输出路径从每次 result.output_hint 读取，不能硬编码 session 或凭mtime猜测。

本次产物规律：`/root/.codex/generated_images/<session>/exec-<uuid>.png`；默认在 CODEX_HOME 下生成，之后复制进调用方项目目录，保留原始文件。内置接口只接受 prompt 和参考图参数，不能承诺专用 size、n、output_path 控制。

## 实测生图

| 候选 | 工具调用耗时（秒） | 原始路径 |
|---|---:|---|
| 1 | 37.544 | `/root/.codex/generated_images/01a19c44-2131-7263-932f-be45596cb0a1/exec-27bde856-265a-46a3-9173-12e3d21ebb8f.png` |
| 2 | 25.437 | `/root/.codex/generated_images/01a19c44-2131-7263-932f-be45596cb0a1/exec-d8dc8017-e015-47fa-a811-c8f2d3c7a50c.png` |
| 3 | 28.719 | `/root/.codex/generated_images/01a19c44-2131-7263-932f-be45596cb0a1/exec-68094b6d-cef6-40ec-be58-1a8959fc85d6.png` |

3/3调用成功；首张约38秒，第二/第三张更快。耗时是JS包围工具调用的墙钟时间，不是模型内部计时，也不代表后续会话固定时延。

成功经验：明确写出精确文本白名单、模块数量、逐条边及方向，3张图文字均正确；把色块改成白底彩色边框后，更接近扁平学术风格。
失败经验：前两张即使写“No gradients”，色块仍有渐变；工具也没有严格遵守2048×1152或1600×900的像素要求，实际都是1672×941。不能将提示词当作检查结果。第3张图使用白底后被选中；为交付严格16:9，用本地画布导出添加8×4像素总白边，成为1680×945，不缩放、不裁切、不修改生成内容。候选原图全部保留。

## 验证结果

- `python3 retrieve_refs.py --query "multi-agent pipeline architecture" --topk 3`：成功，JSON含3条，本地路径存在；ref_160、ref_26、ref_307。已逐张view_image并记录版式取舍。
- `python3 render_plot.py --spec examples/*.spec.json`：成功；系统python3自动重启到现有PaperBanana/.venv，不改该仓库、不安装依赖。
- matplotlib输出 `examples/linear.pdf` + `examples/linear.png`（1984×1535px，84×65mm，600dpi，8.5pt DejaVu Serif，0.8pt线宽）。图像经view_image核对。解析示例数据明确标注，未冒充实验结果。
- 所有3张image_gen候选与最终图经view_image核查；5个文字标签拼写/下划线、模块数量、4实线和1虚线方向通过；318px与992px宽的84mm近似预览中标签可辨识。未做实际纸张打印。
- 防护检查：拒绝截断y轴、无来源误差棒、缺少单位、NaN、数据长度不一致；接受有来源且标明SD的误差棒测试输入。测试输入只是程序校验fixture，没有作为实验图输出。
- skill-creator `quick_validate.py`：`Skill is valid!`。
- PaperBanana git状态前后为空；源码未修改。上游四角色提示词通过AST只读提取，含Apache-2.0许可证与commit记录。

## 最终文件

- 示意图：`/root/haojiang/_tools/paperbanana_skill/examples/diagram/workflow.png`
- 示意图spec：`/root/haojiang/_tools/paperbanana_skill/examples/diagram/workflow.spec.json`
- 数据图：`/root/haojiang/_tools/paperbanana_skill/examples/linear.png`
- 数据图PDF：`/root/haojiang/_tools/paperbanana_skill/examples/linear.pdf`
- 数据spec：`/root/haojiang/_tools/paperbanana_skill/examples/linear.spec.json`
- 逐候选自检：`examples/diagram/NOTES.md`；数据说明：`examples/NOTES.md`。

## 已实测有效的可复用prompt

下面是SKILL.md通用模板的本次完整实例，直接复制可重画该流程；改为其他论文时必须先替换为其原文标签和边表。它通过文字与语义自检，但不保证严格像素尺寸或逐像素色值。

```text

Use case: infographic-diagram.
Create a publication-style flat academic workflow diagram of this precisely specified Codex adaptation of PaperBanana. Canvas exactly 16:9, requested 2048x1152 pixels, white #FFFFFF background, outer margins 7% on every side. No title and no caption inside the image.
Exactly FIVE rectangular modules, with square corners, arranged in TWO rows: upper row has Retriever, Planner, Stylist from left to right; lower row has image_gen below Stylist at the right, and Critic below Planner at the center. Each label is horizontally centered inside its box. Large legible normal-weight Helvetica-like sans serif letters, dark #243447, consistent size, approximately 60px at 2048px width (legible when reduced to 84mm). Exact text whitelist, each appearing ONCE only: "Retriever", "Planner", "Stylist", "image_gen", "Critic". Absolutely no other letters, labels, numbers or symbols.
Exactly FOUR solid thin dark #475569 arrows: Retriever -> Planner left to right; Planner -> Stylist left to right; Stylist -> image_gen vertically down; image_gen -> Critic horizontally left. Exactly ONE dashed thin dark #475569 arrow: Critic -> image_gen, routed BELOW the lower row with two right-angle bends, arrowhead entering the bottom of image_gen. This is the correction feedback path. Single arrowhead per arrow. No extra arrows, no bidirectional arrowheads, no line crossings.
All five boxes have PURE WHITE #FFFFFF interiors, completely identical to the white canvas. No colored fills. Thin 2px outlines only: blue #27638C for Retriever and Planner, green #427A52 for Stylist, orange #B55232 for image_gen, violet #735C93 for Critic. Square corners. Plenty of whitespace between rows and around the feedback path; balanced compact composition. Pure solid colors only, no gradients, no glass, no 3D, no shadows, no texture, no icons, no robot characters, no decorations. The five modules and five directed edges are the complete authorized content.
Candidate C. Absolutely flat white-background technical line drawing. Canvas aspect 16:9. Thin lines. NO fill shading, NO vignette, NO gradients even subtle ones. Large clean labels. Exact spelling image_gen with a literal underscore. Do not add anything.
```
