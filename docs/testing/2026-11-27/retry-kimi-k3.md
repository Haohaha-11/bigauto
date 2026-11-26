# BigAuto 基线审查（fd0dbd5）

审查范围：冻结源码。未执行任何测试或命令；所有"实际行为"均按源码推演。此前 48 项回归通过只覆盖工具层，以下判断不依赖它。

---

## F1 · 续跑语义被绕开：`resume` 在证据损坏时整体报错退出，而不是返回待处理阶段

**严重度**：高（正常使用必踩）

**文件与位置**：`tools/experiment_review.py:69-89`（`resume_point`）

**触发输入**：一个两阶段 run，pilot 已 accepted，之后有人改了 `Experiment/pilot/p01/results.json`（例如补录了一个漏掉的种子），然后执行 `python tools/experiment_review.py resume <项目> study-01`。

**实际行为**：`validate_review` 在 `digest(source) != expected` 处抛 `ValueError`（第 49 行），`main` 捕获后 `return 1`，**不输出任何 JSON**。调用方拿到的是一条错误，而不是"pilot 需要重新评审"这个待处理阶段。更糟的是，`ba-robust/SKILL.md:41` 说"验收后文件丢失或改变时停止跳过，先核对变化并重新评审"——但工具根本没有给出"该回到哪个阶段"的机器可读答案，agent 只能从 stderr 文本里猜。

**合理预期**：按 `references/experiment-review.md:28` 自己的承诺——"`resume` 只跳过文件核对仍通过的 accepted 和明确 skipped；done/failed/provisional 返回为待处理阶段"——证据失效的 accepted 阶段应当**降级为待处理阶段返回**（带上原因），而不是让整个 resume 命令失败。当前实现让"证据变化"这个最需要续跑的场景变成了死路。

**最小修法**：`resume_point` 里捕获 `validate_review` 的 `ValueError`，把该阶段连同原因放进返回值（如 `{"phase": ..., "status": "accepted", "stale": true, "reason": ...}`），由调用方决定重新评审。只有回执文件本身丢失/格式非法才硬失败。

**建议回归**：accepted 后改动 evidence 文件 → `resume` 退出码 0 且输出指向该阶段并标注 stale；现有 `test_changed_frozen_input_blocks_resume_without_rewriting_state` 改为断言新语义。

---

## F2 · `experiment_review.accept` 不校验 phase 的 artifact 是否已设置，空 artifact 阶段可被"验收"

**严重度**：高（漏检误放行）

**文件与位置**：`tools/experiment_review.py:51`（`validate_review`）

**触发输入**：`run_state.set_status(root, run, "pilot", "done")`（不带 `--artifact`，上游允许 artifact 为 None，见 `run_state.py:212-226`），然后提交一份 evidence 里含任意项目内文件的 yes 回执做 `accept`。

**实际行为**：第 51 行 `local_file(root, phase.get("artifact"))`——`phase.get("artifact")` 为 `None` 时，`local_file` 第 26 行 `isinstance(name, str)` 检查会拒绝 None，抛"证据路径不能为空"。看起来挡住了。但注意：**这个错误信息误导**（实际是主产物未登记），且更关键的问题是反过来的情形——如果 `set_status` 时登记了 artifact A，而回执 evidence 里列的是 A 和 B，验收通过；之后 agent 把阶段产物**换成另一个文件**（`set_status ... --artifact other.md`），`resume` 时第 51 行只检查"当前 artifact 在 checked 集合里"，旧回执对新 artifact 的哈希从未被评审过，但只要评审者恰好也列了 `other.md`（比如 evidence 里多列了文件），就会放行一个**从未针对当前主产物做过的评审**。

**合理预期**：accept 时把"验收时的 artifact 路径"冻结进状态（或 handle），resume 时发现 artifact 路径变了就要求重新验收，而不是只要求"当前 artifact 碰巧也在旧 evidence 列表里"。

**最小修法**：`accept` 里把 `phase["artifact"]` 写入 handle（如 `PREFIX + review_path + "#" + digest + "@" + artifact`），`resume_point` 比对当前 artifact 与冻结值，不一致即视为待重新验收（结合 F1 的降级语义）。

**建议回归**：accept 后 `set_status --artifact` 换成 evidence 中另一个文件 → resume 不得静默跳过该阶段。

---

## F3 · `paper_pool.py search --status` 子串匹配把 "spotlight" 匹配进 "not spotlight" 类状态，且 `tier()` 对未知状态默认 1 分（视为录用）

**严重度**：高（科研流程误导：污染"质量排序"的输入池）

**文件与位置**：`tools/paper_pool.py:169-173`（`tier`）、`:322-328`（`search` 的 status 过滤）

**触发输入**：
1. `search "..." --status oral`：过滤条件是 `any(s in r["status"].lower() for s in st)`——子串匹配。若上游某条记录状态为 `"Not Oral"` 或 `"Reject (oral-nominated)"`，`"oral" in "not oral"` 为真，被拒稿的论文进入 oral 筛选结果。
2. `tier("Submitted")` / `tier("Under Review")` / `tier("")`：不匹配任何 TIER 键，落到 `next(..., 1)` 的默认值 **1**——与 "accept" 同级。`stats` 里 `acc = [r for r in rs if r["tier"] > 0]`（第 343 行）会把这些计入 accepted。

**实际行为**：`ba-topic` 第 1 步用 `stats` 看"各会各年的数量与录用分布"、第 4 步用 Oral/Spotlight 锚点校准评审尺度（`ba-topic/SKILL.md:29`）。一个上游数据里状态字段不规范的年份（paperlists 确实存在空状态或 "Submitted" 记录），会让"录用数"虚高、锚点池混入未录用论文，直接喂给独立评审模型做 taste 校准——而 BigAuto 全流程的排序质量就建立在这个池子上。

**合理预期**：未知/空状态应显式归为"unknown"（tier 不计入 accepted，也不计入 rejected，单独报告）；`--status` 过滤用分词后的精确匹配或至少词边界匹配。

**最小修法**：`tier()` 默认值改为 `None`（未知），`stats` 单独统计 unknown；`search` 的 status 匹配改为 `re.search(r"\b" + re.escape(s) + r"\b", status)`。

**建议回归**：缓存里放 `{"title": "X", "status": "Submitted"}` 和 `{"title": "Y", "status": "Reject"}` → `stats` 的 accepted 列不含 X；`--status oral` 不匹配 `"not oral"`。

---

## F4 · `fig_qa.py` 的"图触边"检查用固定 20pt 页边距，双栏模板的栏间图会被误报，跨页大图/表被漏检

**严重度**：中（误报 + 漏检并存，QA 门形同虚设的一半）

**文件与位置**：`tools/fig_qa.py:130-132`

**触发输入**：
1. 误报：IEEE/ACM 双栏模板中一张单栏图，左边缘距页边 20pt 以内是**正常排版**（栏宽本来就贴边），`--check` 直接失败。
2. 漏检：`--expect-figures` 只数 `page_figure_boxes` 检出的框。一张以 `<table>` 排版的结果表（LaTeX booktabs，纯文本绘制）不是 image、不是 Form XObject、drawing 数也可能 <30，**完全不计入 figures**——`ba-table` 的过门（`ba-table/SKILL.md:31-35`）没有任何工具兜底。

**实际行为**：对误报，agent 为了过 `--check` 会去"修"一个没问题的图（浪费时间且可能引入真实问题）；对漏检，`--expect-figures 6` 在含 2 张表 4 张图的稿子里，只要 4 张图检出就通过，表的字号/宽度从未被验证。

**合理预期**：触边检查应相对**栏**而不是页（或至少放宽到可配置阈值并降级为 note）；表要么明确声明不在 fig_qa 范围（并在 ba-table 过门里写清靠什么检查），要么用文本块聚类做基本覆盖。

**最小修法**：触边阈值加 `--margin-pt` 参数（默认 20），低于阈值记 `notes` 而非 `fails`；`ba-table` 过门补一句"表不在 fig_qa 覆盖范围，靠 paper-claim-audit + 编译检查"。

**建议回归**：构造一张左边缘距页边 10pt 的单栏图 PDF → `--check` 通过且 notes 有提示；文档层面核对 ba-table 过门不再暗示 fig_qa 覆盖表。

---

## F5 · `prose_scan.py` 的段末 limitation 计数把"保留真实负结果"也算进限额，与自身豁免条款冲突

**严重度**：中（流程误导：鼓励删掉该留的内容）

**文件与位置**：`tools/prose_scan.py:73-76`；冲突条款在 `ba-writing/SKILL.md:37`（"保留真实的负结果、分母和协议事实"）

**触发输入**：一段 40 词以上、以 "The effect does not transfer to low-resource settings." 结尾的实验结果段——这是 ba-main-exp 明确要求的"趋势和边界"finding。

**实际行为**：第 74 行的正则 `(limit|cannot|does not|do not|not (establish|imply|claim))[^.]*\.\s*$` 命中该段，计入 `limitation_count`；全文超过 2 处 `--check` 即失败（第 78 行）。agent 为了让门变绿，有动机把"在哪里失效"改写成含糊表述或挪到句中——这正是飞书需求里反对的"防御性写作"的反面：**把真实的适用边界磨掉**。

**合理预期**：段末 limitation 限额针对的是"习惯性免责"，不是"作为 finding 的边界声明"。至少应排除含具体条件/数字的边界句（如 "does not hold for X" 带具体 X），或在 FINDINGS.md 登记过的边界不计入。

**最小修法**：正则排除带具体名词/数字的否定句（如 `does not (transfer|hold|generalize) to <具体>` 模式），或在报告中把"疑似免责"与"具体边界"分行列出，只有前者计入限额。

**建议回归**：一段以 "does not transfer to 8B models" 结尾 → 不计入；一段以 "it should be noted that results may not generalize." 结尾 → 计入。

---

## F6 · `imagegen_batch.sh` 的锁是 `mkdir .imagegen-active`，进程被杀后锁目录残留，后续所有运行永久失败

**严重度**：中（续跑语义缺陷，恰好在主打"错误鲁棒性"的路径上）

**文件与位置**：`tools/imagegen_batch.sh:98-103`

**触发输入**：批处理跑到一半 SSH 断开 / 机器重启（`ba-robust/SKILL.md:26-27` 自己花了两条讲 Windows 长任务会死），再次运行同一图目录。

**实际行为**：`mkdir "$lock"` 失败 → "could not acquire figure lock" → 退出 1。锁目录是上次被杀进程的尸体，没有任何 stale 检测（比如锁里写 pid 并检查存活）。trap 只在正常退出/收到信号且 bash 还在时执行；`kill -9` 或断电后锁永存。用户/agent 必须手动 `rmdir`，而错误信息没说要删哪个目录之外还安不安全。

**合理预期**：锁内写 pid + 主机名，获取失败时检查持有者是否存活，死了则回收；至少在错误信息里打印"若确认无任务在跑，删除 <路径>"。

**最小修法**：`mkdir` 成功后 `echo $$ > "$lock/pid"`；获取失败时读 pid 并 `kill -0` 检查，死锁回收；错误信息补路径。

**建议回归**：手动创建 `.imagegen-active/pid` 写入不存在 pid → 运行成功并回收锁；写入当前 shell pid → 拒绝运行。

---

## F7 · `install.sh` 对已有同名非符号链接目录静默 `skip`，用户以为装上了其实没有

**严重度**：中（安装漏检，后续所有 skill 路由静默落空）

**文件与位置**：`tools/install.sh:60-62`

**触发输入**：项目 `.claude/skills/` 下已存在一个名为 `ba-topic` 的普通目录（比如用户之前手动复制过、或另一个工具装的），运行 `bash tools/install.sh <project> --init`。

**实际行为**：第 61 行 `echo "skip $name: $dst exists and is not BigAuto's link" >&2; return 0`——**返回码 0**，安装整体成功，结尾还打印 "Done. In $PROJECT start Claude Code and say: 用 bigauto 从选题开始"。用户启动后读到的是旧版/无关的 ba-topic，与仓库里修复过的版本不一致，且没有任何后续检查会发现（`check_refs.py` 只查仓库内引用，不查安装结果）。

**合理预期**：冲突应显式汇总并在结尾以非零退出或至少醒目标记（"N 个 skill 未安装"），Done 信息不得无条件打印。

**最小修法**：`link` 冲突时累加计数，结尾 `if [ "$skipped" -gt 0 ]; then echo ...; exit 1; fi`（或 `--force` 时覆盖）。

**建议回归**：预置冲突目录 → 安装退出非零且输出列出冲突；无冲突 → 0。

---

## F8 · `run_state.py` 在 Windows 上无锁（`fcntl` 缺失时静默降级），与"单写者契约"叠加等于无防护

**严重度**：低-中（标注为推测的程度见下）

**文件与位置**：`third_party/aris/tools/run_state.py:56-59, 90-111`（third_party 不可改，以下为 BigAuto 适配层建议）

**触发输入**：Windows 上两个进程同时 `accept`/`set_status` 同一 run（例如 agent 在跑 `resume` 的同时监控脚本写状态）。**推测**：`fcntl = None` 时 `_lock` 直接 `yield`，load-modify-save 无互斥；`_save` 用 `os.replace` 原子写，所以不会出半个 JSON，但后写者会覆盖先写者的整个状态（丢失一次状态变更）。

**实际行为**：`ba-robust/SKILL.md:16` 把 `run_state.py` 列为长流程续跑的权威状态源，且 BigAuto 明确支持 Windows（`install.sh:12-14` 专门处理 Git Bash）。Windows 上并发写状态时，一次 `accept` 可能被一次并发 `set_status` 整体覆盖，accepted 记录静默消失——下次 resume 会要求重新评审，用户不知道发生了什么。

**合理预期**：BigAuto 适配层（`tools/experiment_review.py`）在 `fcntl is None` 时自行实现互斥（如 `msvcrt.locking` 或锁文件 + 原子 rename 重试），或在 Windows 上打印一次性警告说明并发不受保护。

**最小修法**：`experiment_review.py` 包一层跨平台锁（msvcrt 分支），不依赖上游修复。

**建议回归**：Windows CI（或 mock `fcntl=None`）下两个线程同时 accept/set → 最终状态包含两次变更，无丢失。

---

## 最值得先改的 3 条

1. **F1 + F2（合并处理）**：`experiment_review.py` 的续跑/验收语义是"错误鲁棒性"承诺的核心，目前证据变化=死路、artifact 变更=可能误放行，两者都直接破坏 ba-robust 的契约。
2. **F3**：pool 的 tier/status 口径污染的是选题排序的输入，属于"科研质量"层面的静默误导，且修复成本极低。
3. **F7**：安装静默 skip 会让用户整个流程跑在旧代码上，所有后续审查结论都失效；一行计数 + 退出码即可堵住。

## 剩余验证边界（本次未能覆盖）

- **模型驱动整链**：15 个 skill 的串联是否真能被一个 agent 顺序执行、各过门是否会被模型如实自检（而不是形式上打勾），源码无法判断，需要真实端到端跑一个 toy 项目。
- **上游 skill 存在性与接口**：`aris:novelty-check`、`aris:result-to-claim` 等只按 `check_refs.py` 的规则核对了路径存在性，未核对它们的实际输入输出契约是否与 ba-* 的假设一致（例如 `run_state.accept` 的 same-family 拒绝依赖 `provenance.model_family` 的覆盖面，未审查该文件）。
- **`data/pool/README.md`、`profiles/default.sh`、`styles/bigauto.mplstyle`、`prompts/`**：被多处引用但未在冻结源码中提供，无法核对内容一致性。
- **fig_qa 对真实 LaTeX 编译产物的检出率**：测试只用 PyMuPDF 合成 PDF，真实模板（IEEE/ACM/Springer）的 Form XObject 结构可能不同。
- **F8 的实际触发频率**：标注为推测，取决于用户是否真在 Windows 上并发操作同一 run。