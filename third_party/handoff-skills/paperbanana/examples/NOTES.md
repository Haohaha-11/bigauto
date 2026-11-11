# 数据图示例

产物：`linear.png`、`linear.pdf`；输入与全部数据：`linear.spec.json`。
来源：解析关系 distance=velocity*time，t=[0,1,2,3,4]秒，速度分别2、3米/秒。不是实验测量，不支撑任何实验性能结论。
命令：`python3 render_plot.py --spec examples/*.spec.json`（在 skill 根目录）。
实测系统 Python 缺 matplotlib，脚本自动复用只读 PaperBanana/.venv；不联网，不安装。
规格：84×65mm，DejaVu Serif 8.5pt，0.8pt 线宽，600dpi PNG + 真矢量 PDF。
已 view_image 检查：Time (s)、Distance (m)、图例 2 m/s 与 3 m/s、全部整数刻度及两条线正确；y 轴从0开始，无上/右框；图例与曲线不重叠。无误差棒，因此没有伪造统计误差或来源。
示意图的 prompt/spec、参考图和逐候选自检见 `diagram/NOTES.md`。
