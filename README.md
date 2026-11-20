<p align="center">
  <img src="docs/assets/hero.png" alt="BigAuto：在你拍板的地方停下来的 auto research" width="100%">
</p>

<p align="center">
  <b>把 auto research 的每一步按你定下的标准做，在该你拍板的地方停下来。</b><br>
  选题 · 调研 · 预实验 · 主实验 · findings · 写作 · 图表 —— 15 个环节 skill，路由到 20+ 个开源研究 skill 与数据源
</p>

<p align="center">
  <img alt="skills" src="https://img.shields.io/badge/BigAuto_skills-15-0072B2">
  <img alt="upstream" src="https://img.shields.io/badge/upstream_sources-20%2B-009E73">
  <img alt="paper pool" src="https://img.shields.io/badge/major--venue_paper_pool-E69F00">
  <img alt="figure refs" src="https://img.shields.io/badge/Figure_1_references-3%2C449-D55E00">
  <img alt="host" src="https://img.shields.io/badge/host-Claude_Code-1F2A37">
  <img alt="visibility" src="https://img.shields.io/badge/repo-private-6B7280">
</p>

---

## 目录

- [为什么需要 BigAuto](#为什么需要-bigauto)
- [全流程一览](#全流程一览)
- [设计原则](#设计原则)
- [架构](#架构)
- [快速开始](#快速开始)
- [一个项目怎么走](#一个项目怎么走)
- [图表流水线](#图表流水线)
- [项目目录与产物](#项目目录与产物)
- [仓库自带工具](#仓库自带工具)
- [站在谁的肩膀上](#站在谁的肩膀上)
- [仓库结构](#仓库结构)
- [维护与扩展](#维护与扩展)
- [目前的限制与路线图](#目前的限制与路线图)

---

## 为什么需要 BigAuto

今天做 auto research，每个环节其实都已经有不错的开源 skill：ARIS 能从方向一路跑到论文，CCFA 擅长故事线和写作，PaperBanana、FigMirror 能出图。我们在真实项目里用下来，问题不在"AI 不会"，而在没有人逼它按标准做：

| 环节 | 实际遇到的缺陷（来自[需求文档](docs/problems.md)） |
|---|---|
| 选题 | 容易变窄，缺少 taste 和动机，给不出多个并行的好命题 |
| 调研 | 读过的文献不留记录，之后无法回访；引用可能是编的 |
| 收敛 | 没有淘汰标准，收敛靠拍脑袋 |
| 预实验 | 做成"跑通了"的演示，只会确认，不会分析和否定 |
| 主实验 | 对少数几个数字反复认证，实验越做越多，findings 却不增加 |
| findings | 只会报数，不会提炼成"结论 + 证据 + 边界" |
| 写作 | 防御性写作，论证不够宏大，陷在工作本身而不是领域 |
| 图表 | 示意图风格差；数据图信息密度低、样式单一；表格不知道怎么排、放哪里 |

BigAuto 不再造一个端到端系统，而是在这些 skill 之上加三样东西：

1. **产物契约**：每个环节在项目的 `Research/`、`Experiment/`、`Writing/` 里留下固定格式的文件，下一环节只读这些文件，不靠会话记忆。
2. **规则与门**：需求文档里定下、上游没有做的规则，例如收敛五条、主实验的展开门、findings 三段式、统计检验需人同意、回退表、制图三步。不满足就不过门。
3. **人的决策点**：勾选题、确认收敛、确认 proposal、预实验后定题、同意做统计检验、决定哪些 finding 进正文、定故事线、选图的风格、回退。到这些点，BigAuto 把选项、推荐和证据摆出来，等你拍板。

---

## 全流程一览

<p align="center">
  <img src="docs/assets/pipeline.png" alt="三条泳道：选题与调研、实验、写作与图表；小旗标出人拍板的环节；主实验可回退到预实验；research wiki 贯穿全程" width="100%">
</p>

| 阶段 | skill | 做什么 | 主要产物 | 你拍板 |
|---|---|---|---|---|
| 初步选题 | `ba-topic` | 先用主要会议论文池、papers.cool 和 arXiv 圈定范围，再并行生成候选；另一模型按锚点排序，并做一轮对抗 | `Research/topic-board.md` | 勾选候选 |
| 调研记录 | `ba-survey` | 读过的论文进 research-wiki，必须带可核验 ID；后面写相关工作只从这里取 | `Research/research-wiki/` | — |
| 第一次收敛 | `ba-converge` | 只按算力和数据淘汰；查新只给"可以做 / 谨慎做 / 放弃"三档，判放弃必须点名论文 | `Research/convergence.md` | 确认 2–3 个 |
| 第二次精读 | `ba-deepread` | 差异表、最可能被拿来质疑我们的论文、领域叙事、proposal | `Research/deepread.md`、`proposal.md` | 确认 proposal |
| 预实验 | `ba-pilot` | 先写预期和否定标准再跑；数据冻结、可复算；像人一样分析结果，并给出 Fig.1 草图 | `Experiment/pilot/<id>/PILOT.md` | 定题或调整 |
| 主实验家族 | `ba-main-exp` | 沿广度、机制、趋势和边界、后果四个方向展开；每个实验先过展开门 | `Experiment/main/<exp>/EXP_CARD.md` | 统计检验需同意 |
| findings | `ba-findings` | 每条写成一句话结论 + 证据 + 适用边界，并经另一模型判定 | `Experiment/FINDINGS.md` | 正文 / 附录 |
| 补充实验 | `ba-support-exp` | 先模拟审稿，每条反驳要么补实验、要么改稿 | `Experiment/support/REBUTTAL_MATRIX.md` | — |
| 格式 | `ba-format` | 先定目标期刊或会议当年的官方模板，建期刊档案 | `Writing/paper/VENUE.md` | — |
| 写作 | `ba-writing` | 预实验后就开写；先列大纲，intro 写多版；不写防御性文字 | `Writing/STORYLINE.md`、`paper/` | 定故事线 |
| 非数据图 | `ba-figure` | 从顶会参考图定风格，再用 Codex 生图，最后矢量化成 PDF 和 PPTX | `Writing/figures/<name>/` | 选风格 |
| 数据图 | `ba-plot` | 选参考图、定图型、按参考风格用库绘制；每张图至少承载一个对比 | `Writing/figures/<name>/` | — |
| 表 | `ba-table` | 主表 ≤2 张且对应正文 finding；booktabs 排版、脚本生成 | `Writing/tables/` | — |
| 贯穿 | `bigauto`、`ba-robust` | 维护 `bigauto.yaml`，处理回退；长任务续跑、超时、远程、会话交接 | `bigauto.yaml` | 回退 |

每个环节路由到哪个上游 skill、过门条件是什么，见 [stage-map.md](skills/bigauto/references/stage-map.md)。

---

## 设计原则

**1. 不重造，路由到最好的上游。** 每个 `ba-*` skill 只写本环节的契约、门和人工决策点，具体做法交给上游 skill：查新用 ARIS `novelty-check`，故事线用 CCFA `storyline-blueprint`，数据图用 FigMirror。上游更新了，刷新一次快照就能跟上。

**2. 产物落盘，下一环节只读文件。** 选题看板、收敛记录、PILOT 协议、EXP_CARD、FINDINGS、STORYLINE 都有固定模板（`templates/project/`）。会话中断、换模型、换人接手，都从磁盘上的状态继续。

**3. 执行者不给自己打分。** 排序、查新、result-to-claim、模拟审稿都交给另一个模型或全新上下文。评审打分前先用锚点校准：优先从有公开评分的 ICLR、ICML、NeurIPS 池里按规则取同领域的高分 Oral 和低分 Reject，其他会议保留录用状态、track、award 和摘要证据，避免把不同口径的分数混在一起。

**4. 展开，而不是反复认证。**

<p align="center">
  <img src="docs/assets/expand.png" alt="主实验家族沿广度、机制、趋势和边界、后果四个方向展开，每个实验先过展开门；只为确认的重跑移到补充实验阶段" width="88%">
</p>

AI 做实验时容易把同一个数字认证一遍又一遍：重跑不需要判断，设计新实验才需要。BigAuto 把两件事分开：
- **实验卫生**（多种子、误差线、公平基线、失败留在分母）在运行层里默认就做，不单独算实验。
- **防御性实验**（整轮重复、换抽样重拟合、堆显著性检验）移到补充实验阶段，每个都必须对应一条具体的审稿反驳。

主实验跑之前先过展开门：写下"如果结果是 X，文章会多出哪句话或哪张图"。如果唯一能多出来的是"结果稳定"，这个实验就不属于主实验家族。

**5. 不写防御性文字。** 论文是发布，不是进度汇报。写作阶段同时套用 CCFA humanization、anti-defensive-writing 的新闻发布会原则和 ARIS 的 launch mindset，再用 `tools/prose_scan.py` 扫禁用词、防御句式和段末习惯性 limitation。真实的负结果、分母和协议事实照常保留。

**6. 人在关键处拍板，其余交给 agent。** 决策点只设在会改变方向的地方，一共九处，其余步骤自动推进。

---

## 架构

<p align="center">
  <img src="docs/assets/architecture.png" alt="三层：底层是上游 skill 与数据（ARIS、CCFA、HERO、PaperBanana、FigMirror、图库、Paper Copilot、SciencePlots），中层是 BigAuto（产物契约、门与规则、人的决策），上层是研究项目的 Research、Experiment、Writing" width="92%">
</p>

- **上游层**（`third_party/`）：20 个 GitHub 来源和交接包里的 skill，以快照形式收入。每个来源附 `UPSTREAM.md`，写明 commit、许可和取舍；`SOURCES.json` 记录收取规则，`LOCK.json` 记录版本。
- **BigAuto 层**（`skills/`）：总控 `bigauto` 加 14 个环节 skill，外加环节地图、项目目录约定和回退表三份规约。
- **项目层**：`tools/install.sh` 把 BigAuto 和所需的上游 skill 以软链接装进项目的 `.claude/skills/`，不写入 `~/.claude`。ARIS 部分交给它自己的安装器，自动带上依赖，并留下可卸载的清单。

---

## 快速开始

**前置条件**：Claude Code；一个已登录的 Codex CLI，用于跨模型评审和生图；Python 3.10+；要编译论文还需要 LaTeX。

```bash
# 1. 克隆（私有仓库）
gh repo clone Haohaha-11/bigauto ~/bigauto

# 2. 装进一个研究项目，并建好 Research / Experiment / Writing 模板
bash ~/bigauto/tools/install.sh ~/research/my-project --init

# 3.（一次性）注册跨模型评审：会写入你的用户级 Claude Code 配置
claude mcp add codex -s user -- python3 "$HOME/bigauto/third_party/aris/mcp-servers/codex-exec/server.py"

# 4. 开始
cd ~/research/my-project && claude
```

进入 Claude Code 后可以直接说：

```text
用 bigauto 开一个新项目：方向是「长视频理解中的检索增强」，目标 NeurIPS 2027，算力 8×H100 两周。
```

想先看安装计划、不落地，加 `--dry-run`。默认安装哪些上游 skill 由 `profiles/default.sh` 决定，可以复制一份改好后用 `--profile` 指定。更多细节见 [docs/install.md](docs/install.md)。

---

## 一个项目怎么走

下面是一条典型路径。括号里是 BigAuto 停下来等你的地方。

1. **选题**：BigAuto 先跑 `paper_pool.py stats` 看这个方向在主要会议的版图，再用 papers.cool 扫近期预印本，并用 `aris:arxiv` 核验值得保留的新文。随后调 ARIS `idea-creator` 并行生成十来个候选，交给另一个模型按来源匹配的锚点排序，并对排在前面的做一轮反方论证。产出 `topic-board.md`，每个候选写清范围、参考、动机和对抗意见。（你勾选 3–5 个）
2. **调研与收敛**：读到的论文都进 `research-wiki`。只按算力和数据淘汰；查新给出三档结论；排序由另一个模型给。（你确认留 2–3 个）
3. **精读**：差异表、最可能被拿来质疑我们的论文、领域叙事，再经 ARIS `research-refine` 打磨出 proposal。（你确认 proposal）
4. **预实验**：先把预期和否定标准提交进 `PILOT.md`，再跑；结果对照预期给结论，再像人一样追问效应大小、出现和消失的条件、有没有更简单的解释，并画出 Fig.1 草图。（你定题，或决定调整、回退）
5. **开写**：预实验一过就开 `STORYLINE.md`，先列大纲，intro 写两三个切入点不同的版本。（你定故事线）
6. **主实验**：每个实验先写 EXP_CARD 过展开门，沿四个方向展开；跑完更新 EXP_CARD，决定下一步往哪个方向展开。（统计检验类实验要你同意）
7. **findings**：提炼成三段式，经 result-to-claim 判定。（你决定哪些进正文）
8. **图表**：头图和主图走三步流水线，数据图用 FigMirror 按参考图风格出，表格由脚本生成。（你选图的风格）
9. **补充实验**：用 `kill-argument` 模拟最强拒稿，逐条补实验或改稿，直到高概率反驳都关闭。
10. **投稿检查**：模板、页数、匿名、claim 与数字一致、引用存在性，全部过门。

结果推翻前面的结论时，按[回退表](skills/bigauto/references/rollback.md)提议退回到哪一步，你确认后再退，原产物移到 `_superseded/` 保留。

---

## 图表流水线

<p align="center">
  <img src="docs/assets/figure-flow.png" alt="三步：从顶会 Figure 1 图库挑风格，用 Codex image gen 生成，再矢量化为可编辑的 PDF 和 PPTX" width="92%">
</p>

| 类别 | 流程 | 用到 |
|---|---|---|
| 头图 / 主图 / 示意图（`ba-figure`） | ① 从 3,449 张顶会 Figure 1 里按 pattern 找参考，归纳 2–3 种风格，由你选定 → ② Codex image gen 出 2–3 个候选，逐字核对文字白名单和箭头 → ③ 重建为可编辑的 PDF 与 PPTX | `tools/gallery.py`、PaperBanana 风格指南、ARIS `paper-illustration-image2`、Codex 版 paperbanana、CCFA visual-composer、draw-in-method、anthropic pptx |
| 数据图（`ba-plot`） | 先写清这张图对应哪个 finding、要表达哪个对比 → 选参考图 → 定图型 → FigMirror 按参考风格出可编辑 matplotlib | FigMirror、CCFA plot recipes、SciencePlots、`styles/bigauto.mplstyle` |
| 表（`ba-table`） | 主表 ≤2 张且每张对应正文 finding，其余进附录；booktabs、siunitx 对齐，caption 首句写结论 | CCFA table-style-guide |
| 统一 QA | 编译后检查图内最小字号、图幅、裁切，并逐页拼版目视 | `tools/fig_qa.py` |

生图提示词里有一条从 v1 带过来的经验：给生图模型列图标词汇表，它会往图里塞无关的装饰图标，所以提示词要写明"只画点名的元素"。

---

## 项目目录与产物

`install.sh --init` 会建好下面的结构。所有产物都有模板，已有文件不会被覆盖。

```
my-project/
├── bigauto.yaml                 当前环节、过门记录、你的决定、待拍板事项、回退记录
├── Research/
│   ├── research-wiki/           论文 / idea / 实验 / claim 四类页面 + 关系图（ARIS）
│   ├── topic-board.md           候选：范围、参考、动机、排序、对抗意见
│   ├── convergence.md           淘汰依据、查新三档、排序、进入预实验的 2–3 个
│   ├── deepread.md              差异表、质疑来源、领域叙事
│   └── proposal.md
├── Experiment/                  code 放 GitHub；ckpt 不进 git
│   ├── pilot/<id>/PILOT.md      先写的协议（预期、否定标准）+ 结果与分析
│   ├── main/<exp>/EXP_CARD.md   展开门 + 实验卫生 + 结果
│   ├── support/REBUTTAL_MATRIX.md
│   └── FINDINGS.md
└── Writing/
    ├── STORYLINE.md             四个问题、大纲、intro 各版本
    ├── FIGURE_PLAN.md           每张图表 → 对应的 claim / finding
    ├── paper/                   期刊模板与正文（含 VENUE.md 期刊档案）
    ├── figures/<name>/          参考、prompt、候选、成品、QA
    └── tables/
```

---

## 仓库自带工具

| 命令 | 用途 |
|---|---|
| `python tools/paper_pool.py stats "<query>"` | 某个方向在主要会议各年的数量、录用、等级和可用评分信号 |
| `python tools/paper_pool.py search "<query>" --venue cvpr,iclr,icml,nips` | 按会议、年份和状态列出相关论文，用于定范围、选锚点 |
| `papers.cool` + `aris:arxiv` | 发现近期预印本，核验 arXiv ID、摘要和 PDF，并进入 research-wiki |
| `python tools/gallery.py search "<query>" --pattern pipeline` | 按标题和 pattern 检索顶会 Figure 1；`fetch <id>` 下载图片 |
| `python tools/fig_qa.py paper.pdf --out qa/` | 图内最小字号、物理宽度、裁切，以及逐页拼版 |
| `python tools/prose_scan.py main.tex` | 禁用词、防御句式、段末 limitation 计数 |
| `bash tools/install.sh <project> [--init] [--dry-run]` | 项目级安装 |
| `python tools/vendor.py [--only <name>]` | 从上游刷新 `third_party/` 快照 |
| `python tools/check_refs.py` | 检查 skill 和文档里引用的路径、skill 名都存在 |

会议论文池的数据来自 Paper Copilot，不含作者、邮箱等个人字段。papers.cool 和 arXiv 负责近期论文发现与核验。各会议年份的覆盖情况见 [data/pool/README.md](data/pool/README.md)。

---

## 站在谁的肩膀上

星标数为 2026-11-11 时的数字，版本见 [`third_party/LOCK.json`](third_party/LOCK.json)，逐项取舍见 [docs/landscape.md](docs/landscape.md)。

| 来源 | ★ | 在 BigAuto 里负责 |
|---|---:|---|
| [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) | 19.0k | 流程骨架：idea 生成与查新、research-wiki、实验计划 / 执行 / 队列、result-to-claim、kill-argument、五层审计、可续跑状态 |
| [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills) | 3.5k | 故事线蓝图、自然写作、visual-composer、160+ 会议模板、投稿检查 |
| [HERO](https://github.com/wanshuiyin/HERO-Anti-OverDefense) | 0.8k | 反过度防御规则；session-handoff、goal-pulse |
| [anti-defensive-writing](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill) | 5.8k | 新闻发布会原则，对付防御性写作 |
| [Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) | 8.3k | 分节写作指南（整理自彭思达的公开笔记） |
| [PaperBanana](https://github.com/dwzhu-pku/PaperBanana) | 7.6k | 参考驱动的出图方法与风格指南 |
| [FigMirror](https://github.com/VILA-Lab/FigMirror) | 0.6k | 按参考图风格出数据图 |
| [topconf-paper-figure-gallery](https://github.com/qwdwqfwq/topconf-paper-figure-gallery) | 1.6k | 3,449 张顶会 Figure 1，用作风格参考 |
| [Paper Copilot / paperlists](https://github.com/papercopilot/paperlists) | 1.0k | 主要会议论文、录用状态与可用审稿统计 |
| [papers.cool](https://papers.cool) | 0.8k | 每日新文发现 |
| [anthropics/skills](https://github.com/anthropics/skills) | 193k | pptx / pdf，用于导出可编辑图 |
| [SciencePlots](https://github.com/garrettj403/SciencePlots) | 9.4k | matplotlib 期刊样式 |
| 参考子集 | — | [K-Dense](https://github.com/K-Dense-AI/scientific-agent-skills)、[Orchestra](https://github.com/Orchestra-Research/AI-Research-SKILLs)、[AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2)、[autoresearch](https://github.com/uditgoenka/autoresearch)、[claim2evidence](https://github.com/Gatsby0916/claim2evidence-skill)、[scholar-forge](https://github.com/hyl-ailab/scholar-forge)、[Awesome-AI4Research](https://github.com/LightChen233/Awesome-AI4Research) |
| 交接包 | — | Codex 版 paperbanana（不需要 API key）、[draw-in-method](https://github.com/Haohaha-11/draw-in-method) |

**和端到端系统的关系**：ARIS、AutoResearchClaw、AI-Scientist 解决的是"能自动做完"。BigAuto 解决的是"每一步按我们的标准做，该停的地方停下来"，所以它直接复用 ARIS 的执行能力，不和它竞争。

---

## 仓库结构

```
bigauto/
├── skills/                  BigAuto 的 15 个 skill
│   ├── bigauto/             总控 + references/{stage-map, project-layout, rollback}.md
│   └── ba-*/                14 个环节
├── third_party/             上游快照（SOURCES.json 收取规则，LOCK.json 版本，各自 UPSTREAM.md）
├── templates/project/       研究项目模板
├── profiles/default.sh      默认安装清单
├── data/pool/               主要会议论文池（top3.jsonl.gz，历史文件名）
├── tools/                   安装、快照、论文池、图库、QA、引用检查
├── styles/ · prompts/       数据图样式、生图提示词模板
└── docs/                    problems.md（需求）· landscape.md（能力匹配）· install.md · assets/
```

---

## 维护与扩展

- **需求变了**：飞书需求文档是唯一来源。改完重新导出到 `docs/problems.md`，再改对应的 `ba-*` skill；每条规则都应能追溯到需求里的一句话。
- **上游更新**：`python tools/vendor.py --only aris`（或不带参数全部刷新），然后跑 `python tools/check_refs.py`。
- **接入新的上游**：在 `third_party/SOURCES.json` 加一条（仓库、角色、include / exclude、用途），运行 `vendor.py`；在对应 `ba-*` skill 里写清什么时候用它；需要安装的话加进 `profiles/default.sh`。
- **改安装内容**：编辑 `profiles/default.sh`。新引用的 ARIS skill 必须加进 `ARIS_SKILLS`，否则研究项目里装不上。
- **README 配图**：由本机 Codex image gen 生成，提示词在 `docs/assets/prompts/`，改图时在原提示词上改、重新生成，再逐字核对文字和箭头方向。

给维护本仓库的 agent 的约定见 [AGENTS.md](AGENTS.md)。

---

## 目前的限制与路线图

**限制**

- 还没在真实研究项目上端到端跑过。安装链路已经在临时项目里验证过（79 个 skill 链接成功，重复安装无冲突，路径引用全部可解析）。
- 回退表和 `ba-robust` 的默认行为是按需求方向起草的，等确认；需求文档的「错误鲁棒性」一节还是空的。
- 论文池里 ICLR 2025 / 2026 只有录用标题：原始数据放在 Git LFS 上，构建机下载失败。换一台机器重跑 `fetch` 和 `build` 即可补全。
- `install.sh` 目前只支持 Claude Code。ARIS、CCFA、HERO、FigMirror 本身都有 Codex 版本，需要时可以手动安装。

**下一步**

- [ ] 用一个真实方向从 `ba-topic` 跑到 `ba-pilot`，按结果修订各环节的门
- [ ] 补全「错误鲁棒性」需求，定稿回退表
- [ ] 补全 ICLR 2025 / 2026 论文池
- [ ] `install.sh` 支持 Codex
- [ ] 为评审锚点和制图风格积累一套人工挑选的好 / 差样例

---

<sub>`third_party/` 下的内容版权归各原作者，各来源的许可证见其 `UPSTREAM.md`。本仓库为私有仓库，仅供内部使用。</sub>
