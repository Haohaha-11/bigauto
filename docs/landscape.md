# 已有 auto research 系统与 skill：能力匹配

对应飞书「已有 auto 系统的做法和可能解决方案（能力匹配和已有解决方案是否合适）」。快照日期 2026-11-11，commit 见 `third_party/LOCK.json`，每个来源的取舍见 `third_party/<name>/UPSTREAM.md`。

## 结论

1. **流程骨架用 ARIS**。它覆盖从找 idea 到 rebuttal 的完整链路（87 个 skill、W1–W6 工作流），并且已经做了飞书里提到的"对抗"和"小实验"：跨模型评审、`kill-argument`、`idea-discovery` 里的 pilot、五层审计链、`research-wiki` 持久知识库、可续跑的运行状态。
2. **写作和故事线用 CCFA**。故事线蓝图、自然语言写作（humanization）、160+ 个会议模板、投稿检查是它的强项。
3. **反过度防御用 HERO + anti-defensive-writing**。前者针对实验与代码里的过度认证（Hashing / Edge cases / Rubrics / Overbuild），后者针对论文里的防御性写作（新闻发布会原则）。这正是飞书"主实验不要陷入过分论证"和"千万不要防御性写作"的两半。
4. **图表没有一个现成方案能单独覆盖**，要组合：topconf-gallery 定风格 → Codex 或 Gemini 生图、Claude 用代码画（ARIS image2 或交接包 paperbanana）→ CCFA visual-composer / draw-in-method 矢量化成 PDF 和 PPT；数据图用 FigMirror 按参考图风格出 matplotlib。
5. **范围和品味要外部池子**。Paper Copilot（paperlists）提供三大会的录用、等级和审稿分，papers.cool 提供每日新文；BigAuto 把前者压成 `data/pool/top3.jsonl.gz`，用作选题范围和评审锚点。
6. **BigAuto 自己补的是上游都没有的**：环节之间的产物契约、飞书里定下的规则（收敛五条、展开门、findings 三段式、统计检验需同意、回退表、制图三步）、人的决策点。

## 环节 × 来源

✓ = 直接覆盖，◐ = 部分覆盖或需组合，— = 不覆盖。最后一列是 BigAuto 补的部分。

| 飞书环节 | ARIS | CCFA | 其他 | BigAuto 补什么 |
|---|---|---|---|---|
| 初步选题：广度 | ✓ idea-creator 多视角并行 | ✓ frontier-ideation | Orchestra brainstorming、K-Dense brainstorming | 用三大会池先定范围 |
| 初步选题：品味 | ◐ taste-calibration 需人给锚点 | ◐ research-taste、idea-reviewer | AI-Scientist-v2 审稿表 | 锚点从池子按规则取 Oral vs Reject |
| 初步选题：动机 | ◐ | ✓ problem-method-blueprint | — | 每个候选必须写"为什么现在 + 必要性证明实验" |
| 调研记录 | ✓ research-wiki | ◐ literature-searcher | scholar-forge 引用校验、paper-qa | 固定放 `Research/research-wiki/`；入库必须有可核验 ID |
| 第一次收敛 | ◐ novelty-check | ◐ idea-reviewer | — | 收敛五条（只按事实淘汰、查新三档、判放弃要点名） |
| 第二次精读 | ✓ research-refine → FINAL_PROPOSAL | ✓ storyline-blueprint | — | 固定四项产出（差异表、质疑来源、领域叙事、proposal） |
| 预实验 | ✓ idea-discovery pilots、experiment-bridge | ◐ experiment-designer | — | 协议先写、否定标准、分析三问、Fig.1 草图 |
| 主实验家族 | ✓ experiment-plan / bridge / queue | ◐ research-engineer | HERO RULES、autoresearch keep/discard | 四个展开方向 + 展开门；防御性实验移出；统计检验需人同意 |
| Findings | ✓ result-to-claim | ◐ | claim2evidence | 一句话结论 + 证据 + 边界；正文 / 附录由人定 |
| 补充实验 | ✓ kill-argument、ablation-planner | ✓ paper-reviewer、rebuttal-writer | AI-Scientist-v2 reviewer | 反驳矩阵：每条反驳补实验或改稿 |
| 回退 | ◐ resumable-runs（只管续跑） | — | — | 回退表（触发 → 退到哪 → 保留什么） |
| 格式 / 模板 | ◐ paper-compile、venue-checklists | ✓ 160+ 模板、submission-checker | scholar-forge 期刊画像 | `VENUE.md` 期刊档案（统计检验等按期刊触发） |
| 写作 | ✓ paper-plan / write / writing、writing-principles | ✓ paper-writer、humanization | anti-defensive-writing、research-paper-writing（彭思达） | 预实验后即开写；intro 多版；人定故事线 |
| 非数据图 | ◐ paper-illustration-image2、figure-spec | ✓ visual-composer（含可编辑重建） | topconf-gallery、PaperBanana、draw-in-method、anthropic pptx | 三步流程：参考定风格（人选）→ 生图 → 矢量化 |
| 数据图 | ◐ paper-figure | ✓ python-plot-recipes | FigMirror、SciencePlots | 每图一个对比；参考图 → 图型 → 库绘制 |
| 表 | ◐ paper-figure | ✓ table-style-guide | — | 主表 ≤2 且对应正文 finding；脚本生成 |
| 错误鲁棒性 | ✓ run_state、experiment-queue、session recovery、watchdog | ◐ continuity | HERO session-handoff、goal-pulse | 汇总 + v1 实战坑（飞书该节待补） |

## 各来源一览

### 收入并安装（adopt）

| 来源 | 规模 | 用在 | 不用的部分 |
|---|---|---|---|
| [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep)（19k★，MIT） | 87 个 skill + Codex 镜像，W1–W6 工作流，跨模型评审，五层审计链 | 选题、调研、精读、全部实验环节、写作起草、审计、续跑 | 专利、证明、海报、演讲、GPU 租用等与论文主线无关的组 |
| [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills)（3.5k★，MIT，v0.12） | 18 个 skill，故事线、自然写作、可视化、160+ 模板 | 写作、格式、图表、idea 优化与评审 | 完整论文 PDF 范例（>1MB 的留在上游） |
| [HERO](https://github.com/wanshuiyin/HERO-Anti-OverDefense)（MIT） | 反过度防御规则 + session-handoff + goal-pulse | 主实验家族、错误鲁棒性 | — |
| [anti-defensive-writing](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill)（5.8k★，MIT） | 新闻发布会原则（中英） | 写作 | — |
| [Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills)（8.3k★） | 彭思达写作笔记的分节指南 | 写作 | — |
| [PaperBanana](https://github.com/dwzhu-pku/PaperBanana)（7.6k★，Apache-2.0，ICML 2026 Spotlight） | 参考驱动的五智能体出图 | 非数据图（风格指南、Critic） | 需要 OpenRouter / Gemini key 的运行入口；改用交接包里的 Codex 版 |
| [FigMirror](https://github.com/VILA-Lab/FigMirror)（VILA Lab） | 按参考论文图风格出可编辑 matplotlib | 数据图 | Web UI 演示素材 |
| [topconf-paper-figure-gallery](https://github.com/qwdwqfwq/topconf-paper-figure-gallery)（1.6k★） | 3,449 张六大顶会 Figure 1，按 pattern 分类 | 非数据图第 1 步（定风格） | 图片本体按需下载（`tools/gallery.py fetch`）；FigureForge 的 CLIP 模型 |
| [paperlists / Paper Copilot](https://github.com/papercopilot/paperlists)（1k★） | 各会议论文、录用状态、审稿统计 | 选题范围、品味锚点、收敛统计 | 原始 JSON（260MB）不入库，`tools/paper_pool.py fetch` 下载到缓存 |
| [anthropics/skills](https://github.com/anthropics/skills) | pptx / pdf / docx / xlsx / skill-creator | 矢量化导出 PPT 与 PDF | 其余非科研 skill |
| [SciencePlots](https://github.com/garrettj403/SciencePlots)（9.4k★，MIT） | matplotlib 期刊样式 | 数据图样式底座 | — |
| 交接包 skills（haojiang-windows） | Codex 版 paperbanana、draw-in-method | 非数据图第 2、3 步 | — |

### 收入作参考（reference，不默认安装）

| 来源 | 读什么 |
|---|---|
| [claim2evidence](https://github.com/Gatsby0916/claim2evidence-skill) | claim → evidence 的 Build / Improve / Audit 三模式，顶会拒稿风险表 |
| [scholar-forge](https://github.com/hyl-ailab/scholar-forge) | 引用校验脚本、期刊画像、GB/T 7714 |
| [K-Dense scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills)（57k★，子集） | 头脑风暴、假设生成、批判性思维、同行评审、科学写作与可视化、统计功效 |
| [Orchestra AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs)（14k★，子集） | 双循环 autoresearch、ML 论文写作、academic-plotting、rigor-reviewer |
| [uditgoenka/autoresearch](https://github.com/uditgoenka/autoresearch)、[karpathy/autoresearch](https://github.com/karpathy/autoresearch) | 目标 + 机械指标 + keep/discard 循环 |
| [AI-Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | NeurIPS 审稿表与 few-shot 审稿、树搜索实验 |
| [Awesome-AI4Research](https://github.com/LightChen233/Awesome-AI4Research) | AI4Research 综述论文列表 |
| [papers.cool](https://github.com/bojone/papers.cool) | 站点用法；工具本身是 https://papers.cool |

### 只读不收

| 来源 | 为什么只读 |
|---|---|
| [AutoResearchClaw](https://github.com/aiming-lab/AutoResearchClaw)（15k★） | 端到端 idea → paper，HITL 六种介入模式；介入设计可参考，但与 ARIS 重叠 |
| [EvoScientist](https://github.com/EvoScientist/EvoScientist) | 自进化研究智能体与记忆；框架型，不是 skill |
| [paper-qa](https://github.com/Future-House/paper-qa) | PDF RAG 带引用；需要本地论文库问答时 `pip install paper-qa` |
| [AI-Researcher](https://github.com/HKUDS/AI-Researcher)、[AgentLaboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) | 端到端系统，流程与 ARIS 重叠 |

## 和已有系统比，BigAuto 的定位

- 不是又一个端到端系统。ARIS、AutoResearchClaw、AI-Scientist 解决"能自动做完"；BigAuto 解决"每一步按我们定下的标准做、该停的地方停下来给人拍板"。
- 不复制上游流程。每个 ba-* skill 只写本环节的契约、门和人工决策点，具体做法调用上游；上游更新时 `python tools/vendor.py` 刷新快照。
- 需求来自真实使用中的缺陷清单（`docs/problems.md`），每条规则都能追溯到飞书里的一句话。
