# 论文图尺寸速查（2026-11-02 核对）

中英文稿件都按目标期刊模板确定尺寸，语言本身不决定栏宽。下面分别列出版社公开规则与本 skill 的工作建议；84/170mm 是本项目的常用工作尺寸，不是所有出版社统一规格。

| 项目 | Elsevier | Springer | 本 skill 工作默认（中英文均可） |
|---|---|---|---|
| 单栏宽 | 90mm | 多数期刊 84mm | 84mm；示意图 1:1 |
| 中间宽 | 140mm（1.5栏） | 129mm；另有 39mm | 根据实际版面 |
| 双栏宽 | 190mm | 多数期刊 174mm | 170mm；示意图 16:9 |
| 高度 | 由具体期刊版面决定 | 上述期刊版式通常 ≤234mm | 84×65mm 数据图；双栏图约 170×95.6mm |
| 字号 | 本表所引具体期刊指南 8–12pt | 最终尺寸通常 8–12pt | 数据图 8–9pt（默认8.5），不随导出 DPI 改字号 |
| 字体 | 标准字体，具体指南如 Arial/Times New Roman | 图中文字一致、避免轮廓/阴影效果 | 数据图 DejaVu Serif；示意图清晰 sans serif；中文须另选覆盖中文的本地字体并检查缺字 |
| 线宽 | 依具体期刊要求 | 依具体期刊要求 | 曲线/坐标框 0.8pt，示意连线建议 0.5–0.8pt；这是本项目建议 |
| 导出 | 公开概述建议 EPS/PDF/TIFF/JPEG | 投稿以具体期刊 artwork guide 为准 | 数据图 PDF（嵌入字体）+PNG；矢量图保留 SVG 源文件并导出 PDF |

Elsevier 官方尺寸表给出位图照片 300dpi、组合图 500dpi、线稿 1000dpi；不要把 1600px 的工作流下限当作所有类型的投稿门槛。[官方尺寸表](https://www.prod.webpresence.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing)

Elsevier 上述字体示例来自一个具体期刊指南，不能扩展为所有期刊强制规定。[Biological Psychiatry: CNNI 作者指南](https://legacyfileshare.elsevier.com/promis_misc/bpsc-guide-for-authors.pdf)。格式参考 [Elsevier artwork overview](https://www.elsevier.com/about/policies-and-standards/author/artwork-and-media-instructions/artwork-overview)。

Springer 39/84/129/174mm、234mm 高及 8–12pt 来自其公开作者指南；书籍/小开本可能使用其他尺寸。[Springer 作者指南](https://media.springer.com/full/springer-instructions-for-authors-assets/pdf/1606670_174676984_IforA-BRJB%20March%202021.pdf)

换算：`px = mm / 25.4 × dpi`；`pt = mm / 25.4 × 72`。84mm 宽在 300/600dpi 下约为 992/1984px；170mm 为 2008/4016px。PNG 的 DPI 元数据或插值放大不会增加细节；含很多文字的纯线稿优先真正的 PDF/SVG 矢量，避免把 PNG 包进 PDF 后称作矢量。单栏可读性要在最终物理尺寸核对，屏幕预览只是近似。
