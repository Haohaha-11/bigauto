## 审查结论（基线 fd0db58）

工具回归确实比较扎实（验收状态机、安装幂等、批图缓存语义都有覆盖），但我在“正常使用路径”上找到以下真实问题。按用户影响排序，均附源码证据。

---

**F1｜高｜`tools/paper_pool.py` / `tools/gallery.py`：用户查询直接当正则用，普通关键词即崩溃**
- 位置：`paper_pool.py` `match()` L315-318（`re.search(pat, text, re.I)`），`search()`/`stats()` 未捕获 `re.error`；`gallery.py` L28 同样。
- 触发输入：`python tools/paper_pool.py search "C++"`、`search "attention (Transformer)"`、`search "query?"`——任何含未闭合括号 / `+` / `?` / `*` 的自然关键词。
- 推演行为：`re.search` 抛 `re.error: missing ), unterminated subpattern` / `multiple repeat`，未捕获 → 裸 traceback，退出码非结构化。ba-topic 第 1 步就要求用“关键词|同义词”检索，用户第一次跑就撞。
- 合理预期：查询按字面或安全降级处理；至少给出可读错误而不是堆栈。
- 最小修法：`try: pat = re.compile(query, re.I) except re.error:` → 报“查询含正则特殊字符，已按字面匹配”并用 `re.escape(query)` 重试。
- 回归建议：`search "C++"`、`search "a(b"` 两个用例断言退出码 0 且有结果/空结果而非异常。

**F2｜高｜`tools/fig_qa.py`：raster 图完全绕过字号门，但 ba-figure/ba-plot 的过门声称“字号 ≥8pt 已通过”**
- 位置：`fig_qa.py` L126-128——`minimum is None` 时只进 `report["notes"]`（"visually verify typography"），不进 `fails`；`--check` 只看 `fails`（L145）。
- 触发输入：一张 Codex 生成的 PNG 图（含 5pt 小字）直接 `\includegraphics` 进 `main.pdf`，跑 `fig_qa.py ... --check`。
- 推演行为：该图为 image kind，`min_font_in` 提取不到文本 → 仅一条 note，`--check` 退出 0，“通过”。而 AI 制图恰恰是需求里点名的主要缺陷来源，正文 raster 图正是最该查字号的对象。过门（ba-figure L43：“fig_qa 通过（正文图字号 ≥8pt…）”）因此变成误放行。
- 合理预期：过门要么真的覆盖 raster 图，要么显式承认“raster 图需人工签字”，不能默认静默通过。
- 最小修法：`--check` 模式下，image-kind 且 `n_text_spans==0` 的图加入 fails（或新增 `--allow-raster-figures <n>` 让人显式声明有几张需目检），ba-figure 过门同步改写。
- 回归建议：现有 `test_fig_qa_reports_two_images_and_unknown_font` 断言 returncode 0——应改为断言该场景在新规则下失败或需显式豁免。

**F3｜中高｜`paper_pool.py mean_rating()`：rating 列表只取第一个元素，却当“均值”参与排序和统计**
- 位置：L176-196（`if isinstance(v, list): v = v[0]`），`search()` L329 用它排序，`stats()` L341-346 输出到列名 `mean_rating`。
- 触发输入：上游某会议 `rating_avg` 为按审稿人列表 `[3, 6, 8, 6]`（paperlists 对部分 venue 提供列表形式）。
- 推演行为：取 3 分（第一个审稿人）当均值；`search` 排序和 ba-topic 的"stats 看录用分布"都基于单个人分数排序，且列名叫 mean_rating——实际是 first_rating。这直接污染选题阶段“参考物质量”的判断口径。现有测试只测了 `[4.5]` 单元素列表，掩盖了多元素行为。
- 合理预期：列表为全数值时取算术平均；或字段/列名如实标注为“首个指标”。
- 最小修法：`v` 为列表时过滤出可转 float 的元素取均值（全失败才回退 recommendation_avg / None）。
- 回归建议：`mean_rating({"rating_avg":[3,6]}) == 4.5`；`["N/A", 5] == 5`。

**F4｜中｜池未构建时 `search`/`stats` 裸 traceback，而多个 skill 把 search 当前置已存在**
- 位置：`paper_pool.py` L309-313 `load()` → `gzip.open(POOL)`；ba-survey 步骤 1、ba-deepread 步骤 1 直接叫用户 `tools/paper_pool.py search`，没提先 `fetch`/`build`（只有 ba-topic 提了完整三步）。
- 触发输入：新装项目，按 ba-survey 指引直接跑 `search`（`data/pool/top3.jsonl.gz` 未生成）。
- 推演行为：`FileNotFoundError` 裸堆栈，退出码 1 但无指引。
- 合理预期：提示“检索池未构建，先运行 `fetch --venues core && build`”。
- 最小修法：`load()` 前检查池文件存在，不存在时 `SystemExit` 带指引文案。
- 回归：池缺失时调用 search 断言 stderr 含 "fetch"。

**F5｜中（含对 MSYS 默认行为的推测，已标注）｜Windows Git Bash 默认配置下 `install.sh` 的 `ln -s` 不是软链接**
- 位置：`tools/install.sh` L62 `run ln -s "$src" "$dst"`；L60-61 对已存在目标直接 `skip`；测试 `tests/test_install.py` L25 恒设 `MSYS=winsymlinks:nativestrict`。
- 触发输入：Windows Git Bash 默认环境（未设 `MSYS=winsymlinks:*`，无开发者模式/管理员）运行 `bash tools/install.sh <dir> --init`。
- 推演行为（推测部分：MSYS 在未设 winsymlinks 时 `ln -s` 对目录做递归复制，这是 Git Bash 的知名默认行为）：项目 `.claude/skills/` 下是一份**快照副本**而非链接。此后 BigAuto 仓库更新后，重跑 install 时 `link()` 见 `$dst` 已存在即 skip——项目技能**永不更新**且无任何提示。若用户设了 `nativestrict` 但系统不支持原生符号链接，`ln -s` 报错，在 `set -e` 下脚本中途死亡，留下半装状态。测试永远设置 nativestrict，两种真实路径都无覆盖。
- 合理预期：安装完成时能区分“链接成功”与“降级为复制”，并明确告知复制模式下更新需重装。
- 最小修法：`ln -s` 后检查 `[ -L "$dst" ]`；不是链接（被复制）时打印显著警告“快照模式：BigAuto 更新后需删除 `$SK` 重装”；`ln -s` 失败时给出 Windows 符号链接启用指引而不是静默中止。
- 回归：不设 `MSYS` 环境变量跑一次 install，断言出现快照警告或链接成功二选一有明确输出。

**F6｜中低｜`paper_pool.py tier()`：空/未知 status 默认记为“已录用” tier 1，掺入 accepted 与排序**
- 位置：L169-173 `return next((t for k, t in TIER.items() if k in s), 1)`；`stats()` L343 `acc = [r for r in rs if r["tier"] > 0]`。
- 触发输入：上游记录 status 为空、或 "Waitlist"、"Under Review" 之类未列入 TIER 且不含 reject/withdraw/desk 的值。
- 推演行为：tier=1，被计入 stats 的 "accepted" 列，并在 `search` 排序中与 Poster 同档。ba-topic/ba-deepread 拿这份分布当“近两年收录参考”，把未录用/状态不明的论文当录用计数——正是需求里“引用与证据要可核验”要防的口径污染。
- 合理预期：未知/空 status 不应默认算录用，应归 0 或单独标 unknown。
- 最小修法：`s` 为空或未命中任何已知关键词时返回 0（并在输出标 unknown），`stats` 把它们单列。
- 回归：`tier("Waitlist")==0`、`tier("")==0`；stats 中 unknown 行不进 accepted。

**F7｜低｜`tools/imagegen_batch.sh`：异常中断后 `.imagegen-active` 锁目录永久卡死后续批次**
- 位置：L98-103（`mkdir "$lock"` 失败即 `exit 1`，锁内无 pid/时间戳，无陈旧判断）。
- 触发输入：进程被强杀（kill -9、机器断电、SSH 掉线——ba-robust 自己列为常态场景）后重跑批图。
- 推演行为：每次都报 "could not acquire figure lock" 退出 1，没有任何自愈或清理指引；用户只能手动找隐藏目录删。
- 合理预期：锁能区分“正在运行”与“残留”，残留时提示人工删除的具体路径。
- 最小修法：锁目录里写 `date +%s`，获取失败时读取时间戳，超过阈值（如 24h）提示“疑似残留锁：<路径>，确认无运行中任务后删除”，仍不自动删（保守）。
- 回归：预置 `.imagegen-active` 后运行，断言错误信息包含路径与清理指引。

---

## 最值得先改的 3 条

1. **F2**：这是唯一一条“门形同虚设”的漏检——过门文字承诺了字号检查，实现恰好放过最需要检查的 AI 生图。修起来也便宜（几行 fails 判定 + 过门措辞）。
2. **F1**：选题第一步的必经命令对普通关键词直接崩溃，影响所有新用户的第一次体验。
3. **F3**：选题排序和录用统计的口径失真直接影响“品味/参考”这条需求的核心，且现有测试恰好只覆盖了不暴露问题的单元素列表。

## 剩余验证边界

- 我只审了冻结源码，未运行任何命令；F5 中“MSYS 默认 `ln -s` 复制目录”是文档级已知行为，具体表现需在一台未配置 winsymlinks 的 Windows 机器上实测确认。
- `third_party/`（ARIS `provenance.model_family`、research_wiki、figmirror 等）只能审到引用一致性，其内部行为（如 `ingest_paper` 参数是否存在、`run_state` family 判定的准确性）未验证。
- `data/pool/README.md`、`profiles/default.sh`、`docs/install.md` 不在冻结包内，相关引用是否悬空无法确认。
- prose_scan 的 `COMMENTS` 替换逻辑我逐 token 核对过（match 对象 `token[0]` 的用法使 `\\.` 分支实际是 no-op），未发现误删/误报，故未列入。