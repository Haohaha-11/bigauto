# 头图 / 主图生成模板（codex image_gen 草稿 → 矢量重建）

用法：把下面模板填好后，用本机 codex 跑：
```bash
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex exec --sandbox workspace-write -C <figdir> --skip-git-repo-check "$(cat prompt.txt)"
```
codex 会调用内置 image_gen，把结果文件复制到 `<figdir>/candidate-N.png`。生成 3 张后用 Critic 清单逐张核对；通过的候选只作为版式参考，最终用 SVG/TikZ 重建。

## 内容契约（先填，冻结后再生图）
```
目的（一句话，读者应看出什么）：
目标版面：双栏 164.6mm / 单栏 122mm，比例 16:9 或 3:2
模块（精确数量 N，每个一个动词短语标题）：
  1. <标题> — 内含文字白名单：[...]
  2. ...
边表（起点 -> 终点，实线=数据流 / 虚线=控制或反馈，箭头方向）：
颜色（hex）：文字 #243447；箭头 #475569；模块描边各自 hex（Okabe-Ito 子集）；模块内部纯白
不允许：标题/图注写进图里、机器人/云/齿轮图标、渐变、阴影、3D、玻璃质感、白名单外文字
```

## 生图 prompt（填模板）
```
Use case: paper overview figure, flat academic line art, white background #FFFFFF, outer margin 6%.
Canvas 16:9, 2048x1152 px. No title or caption inside the image.
Exactly N modules laid out left-to-right: [module 1 at left third: ...], [module 2 at middle: ...], [module 3 at right: ...].
Text whitelist (verbatim, no other text anywhere): ["...", "...", "..."].
Typography: Times-like serif, consistent size, all labels readable at 8pt when printed 165 mm wide.
Edges: [A -> B solid arrow, meaning ...], [B -> C dashed arrow, meaning ...].
Palette: text #243447, arrows #475569, module outlines #0072B2 / #D55E00 / #009E73, pure white module interiors, thin 2px strokes.
No gradients, glass, texture, shadows, 3D, icons, decorations, robots, clouds, gears, or extra modules.
Then copy the generated image to ./candidate-1.png and print its absolute path.
```

## Critic 清单（每张候选）
- 文字逐字与白名单一致？（大小写、下划线、数字）有无乱码/漏字/多字？
- 模块数量、边的起止与方向、实虚线语义是否正确？
- 有无白名单外内容、装饰、图标、渐变、阴影？
- 缩到最终宽度后（双栏 165mm ≈ 1950px@300dpi）标签是否 ≥8pt 等效？
- 结论：采用为版式参考 / 淘汰（写原因）

## 矢量重建
- 用 `tools/svg_overview.py`（按候选版式手工写 SVG：rect + text + path），字体 Times New Roman，文字可选中；导出 PDF（cairosvg 或 Inkscape）。
- 重建后再过一次 Critic 清单和 `fig_qa.py`。
