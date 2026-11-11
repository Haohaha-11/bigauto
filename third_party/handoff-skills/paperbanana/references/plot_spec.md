# 数据图 JSON 契约

调用 `python3 render_plot.py --spec a.spec.json b.spec.json`。支持折线/点线图和对称 y 误差棒；其他统计图类型需扩展确定性 matplotlib 路线，不能伪装成折线。示意图 spec 在 `examples/diagram/` 下，不能传给本脚本；`examples/*.spec.json` 仅匹配数据图示例。

| 字段 | 含义 |
|---|---|
| `kind` | `plot`（默认）；其他类型拒绝 |
| `data_source` | 必填，真实数据文件/表格/采集流程或明确的解析公式来源；脚本检查存在性，作者仍须核实内容 |
| `x_label`, `y_label` | 必填，物理量名称 |
| `x_unit`, `y_unit` | 必填，如 `s`, `m`, `%`；无量纲用 `1`，计数用 `count` |
| `series` | 非空列表，每条含 `label`, 等长有限数值数组 `x`, `y` |
| 每条 `yerr` | 可选，同长度非负数值数组；不自动估计、不填充 |
| 每条 `error_source`, `error_type` | 有 yerr 时必填；来源说明和 `SD`/`SEM`/`CI`/`measurement`；CI 要在来源中写置信水平及算法 |
| 每条 `color`, `marker`, `linestyle` | 可选；默认色盲较易区分的颜色加不同标记 |
| `size_mm` | `[宽,高]`，默认 `[84,65]`；PDF 保留物理画布尺寸，不使用 tight 裁剪改变尺寸 |
| `font_size`, `font_family` | 默认 8.5pt、DejaVu Serif；支持 8–9pt，Times New Roman/Times 需本地存在，否则 matplotlib 可能回退 |
| `legend`, `legend_loc` | 默认 true、best；每条系列仍须有 label |
| `dpi` | 默认 600；允许 300–1200；只影响 PNG，PDF 曲线保持矢量 |
| `output` | 输出基名，不带扩展名；相对路径以 spec 所在目录为基准；生成 `.pdf` 和 `.png`（重跑覆盖同名产物） |
| `xlim`, `ylim` | 可选；拒绝隐藏数据/误差棒，ylim 必须包括 0；不支持 log/broken axis |
| `x_ticks`, `y_ticks` | 可选整数刻度数组；默认 MaxNLocator 整数刻度；不改动原始数据精度 |
| `title` | 可选，默认不绘制；正式图注应留在论文正文 |

误差棒例（仅表示字段结构，不是实验数据）：
```json
{"label":"measurement", "x":[1,2], "y":[4,8], "yerr":[0.2,0.3],
 "error_type":"SD", "error_source":"填写真实原始数据路径、重复次数及 SD 计算过程"}
```
脚本执行格式与范围验证，不证明单位/来源/统计计算的真实性，Codex 必须对照原始材料。示例 `linear.spec.json` 是 `distance=velocity*time` 的解析序列，不能用于支持论文实验结论。
