# BigAuto v2

把 auto research 的每一步按我们定下的标准做，到该人拍板的地方停下来。

BigAuto 不是又一个端到端系统。选题、调研、实验、写作、画图，每一步都已经有做得不错的开源 skill（ARIS、CCFA、HERO、PaperBanana、FigMirror……）；它们的问题不是"不会"，而是没有固定的产物、没有过不去就停的门、没有人拍板的节点。BigAuto 在它们之上加这三样：

1. **产物契约**：每个环节在项目的 Research / Experiment / Writing 三个文件夹里留下固定格式的文件，下一环节只读这些文件。
2. **规则**：飞书需求文档（[docs/problems.md](docs/problems.md)）里定下、上游没有做的规则——收敛五条、主实验展开门、findings 三段式、统计检验需同意、回退表、制图三步。
3. **人的决策点**：勾选题、确认收敛、确认 proposal、预实验后定题、决定 findings 进正文、定故事线、选图的风格、回退。

## 流程

```
选题和调研   ba-topic ─→ ba-converge ─→ ba-deepread        （ba-survey 贯穿：research-wiki 调研记录）
                 │人勾选       │人确认         │人确认 proposal
实验         ba-pilot ─→ ba-main-exp ─→ ba-findings ─→ ba-support-exp
                 │人定题       │统计检验需同意  │人定正文/附录
写作和图表   ba-format（先定模板）· ba-writing（预实验后开写，人定故事线）· ba-figure（人选风格）· ba-plot · ba-table
贯穿         bigauto 总控（bigauto.yaml、回退）· ba-robust（续跑、超时、远程、会话交接）
```

每个环节用哪个上游 skill、产物在哪、过门条件是什么：[skills/bigauto/references/stage-map.md](skills/bigauto/references/stage-map.md)。

## 快速开始

```bash
bash tools/install.sh ~/research/my-project --init     # 装 skill（项目级软链接）+ 建目录模板
cd ~/research/my-project && claude                     # 然后说：用 bigauto 从选题开始
```

跨模型评审、生图、Codex 的设置见 [docs/install.md](docs/install.md)。

## 仓库结构

```
skills/              BigAuto 自己的 15 个 skill（bigauto 总控 + 14 个环节 ba-*）
third_party/         上游快照（20 个 GitHub 来源 + 交接包 skill），取舍规则 SOURCES.json，版本 LOCK.json
templates/project/   研究项目模板：bigauto.yaml、Research/、Experiment/、Writing/ 下各环节产物的格式
profiles/default.sh  默认安装哪些上游 skill
data/pool/           三大会论文池（ICLR/ICML/NeurIPS 2023–2026，53,576 条），选题范围与品味锚点
tools/               install.sh、vendor.py、paper_pool.py、gallery.py、fig_qa.py、prose_scan.py、check_refs.py 等
styles/ prompts/     数据图样式、生图提示词模板（v1 沿用）
docs/                problems.md（需求）、landscape.md（已有系统能力匹配）、install.md
```

## 用了哪些上游

流程骨架 ARIS，写作与模板 CCFA，反过度防御 HERO + anti-defensive-writing，图表 topconf-gallery + PaperBanana + FigMirror + SciencePlots，范围与品味 Paper Copilot + papers.cool。逐项对比和取舍见 [docs/landscape.md](docs/landscape.md)。

`third_party/` 下的内容版权归各原作者，本仓库为私有仓库，仅供内部使用；每个来源的许可证见其 `UPSTREAM.md`。刷新快照：`python tools/vendor.py`。

## v2 相对 v1

| | v1（2026-11-06） | v2（2026-11-11） |
|---|---|---|
| 形态 | 规范文档 + 7 个小脚本，包在 ccfa 外 | 15 个可安装的 skill，路由到 20+ 个上游来源 |
| 需求来源 | 1104 文档的缺陷清单 | 同一文档人工修订版（收敛五条、主实验展开、制图三步等） |
| 选题范围 | 无外部数据 | 三大会论文池 + 顶会 Figure 1 图库 |
| 非数据图 | 先要求矢量重建，后改为直接生图 | 参考定风格 → 生图 → 矢量化（PDF + PPT）三步 |
| 安装 | 无 | `tools/install.sh` 项目级安装，ARIS 部分走其官方安装器 |

## 目前的限制

- **还没在真实项目上端到端跑过**。安装链路在临时项目里验证过（79 个 skill 链接成功、路径引用全部可解析），各环节的实际效果要在第一个项目里检验。
- **回退表**（`skills/bigauto/references/rollback.md`）和 **ba-robust 的默认行为**是按飞书要求起草的，飞书原文只有方向，需要人确认。
- 飞书「错误鲁棒性」一节还是空的；ba-robust 先汇总了上游做法和 v1 踩过的坑。
- 三大会池里 ICLR 2025/2026 只有录用标题（数据在 Git LFS 上，构建机下载失败），详见 [data/pool/README.md](data/pool/README.md)。
- `tools/install.sh` 目前只装 Claude Code 的项目目录。
