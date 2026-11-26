## 复核结论（仅静态阅读，未运行任何测试或工具）

### 逐项核对修复目标

1. **未知录用状态保守统计**：`status_info` 的状态机顺序（negation 清洗 → withdrawn → rejected → submitted 类 → 正向 label）与测试用例表逐一推演一致：`Not Accepted`→rejected、`unaccepted`→unknown（`\baccept` 无法匹配词内）、`oral-nominated`→unknown（负向先行断言拦截）、`Poster (not oral)`→accepted/1、`Not Highlight`→unknown、`Withdrawn (Oral)`→withdrawn/0。`record_tier` 用 `status_tier is None or == 0` 阻止 award 提升未知/拒绝记录，序列化值与 load 重算一致。stats 的 unknown/withdrawn 不进均值分母，与裁定相符。`gallery_fallback` 由 `max(1,…)` 改为 `record_tier`，Submitted 类从 1 变 None——这是有意的保守化，search 排序已用 `tier if not None else -1` 兜底，未发现崩溃路径。源码层面有效。

2. **字面搜索/显式 regex**：`compile_query` 对非 regex 按 `|` 拆分并 `re.escape`，`"a(b"`、`"C++"`、`"query?"` 均按字面匹配；regex 模式编译失败转 `SystemExit("Invalid --regex…")`。`match` 接受编译对象或字符串，`search/stats` 先编译一次传入，无重复编译。gallery.py 的 `if __package__` 双路 import 在包内与脚本两种执行方式下均可解析。有效。

3. **缺 pool 友好提示**：`load` 先 `is_file` 检查再 `SystemExit`，消息含 fetch/build 指引与路径，无 traceback，且不会误创建文件。有效。

4. **负结果不被文风误拦**：prose_scan `--check` 仅由 FORBID 决定退出码，防御句式与段尾否定改为 review candidate 输出（含尾句摘录）。SKILL.md 过门同步改为人工复核。与测试断言（3 of 3 通过且含 "review"）一致。注意这是**放宽**：原“段末 limitation ≤2”硬门移除，属修复目标授权的契约变更，不算回归。

5. **宽图不忽略、margin 可配置**：`sizeable(embedded=True)` 对显式 image/form 取消 0.95 上界，宽矢量经 form 检测、宽位图经 image 检测；越界（`page.rect.contains`）恒失败，margin 内超界由 `--margin-pt`（默认 20，与旧行为同阈值）判定，非法值 `parser.error`。退出码 1/2 语义与文档一致。有效。

6. **位图字号未知**：`has_raster` 判定与 `minimum is None` 并列进 `needs_review`，`--check` 下 fails 优先返回 1、否则 needs_review 返回 2，无 fails 且无 needs_review 返回 0。`status` 字段三态。SKILL 两处更新与实现匹配。有效。边界：`rect.intersects` 可能把同页相邻无关位图也算进矢量图，导致误升级为 needs_review（返回 2），保守方向，不构成阻塞。

7. **安装预检与链接探测**：check_link 预检在任何写之前（含 .bigauto/root 与 mkdir），冲突即 exit 1；link() 复查防 TOCTOU；`winsymlinks:nativestrict` 强制 + 真链接探测（ln -s 后 `[ -L ]` 验证）在真实写入前拦截复制降级。五个新测试的断言路径与实现顺序一致。有效。**一个保留疑点**：注释自述“ARIS dry run creates a project lock”，而新预检对已存在项目跑 ARIS `--dry-run`；若 ARIS dry run 确会写锁文件，则失败分支宣称“尚未写入项目”可能不严格成立。ARIS 内部不可见，无法裁定；现有测试未覆盖“ARIS 预检失败且项目已存在”的快照断言。建议补一条此类测试或把预检也指向 scratch 目录。不构成已知阻塞。

8. **批图锁 owner + 人工恢复**：owner.txt 写 pid/host/started；mkdir 失败分支输出恢复命令（%q 转义含空格路径），不删锁；`cleanup_lock` 用 EXIT trap 保留原退出码，清理失败且原码为 0 时改 1；legacy 无 owner.txt 与未知 owner 均拒绝自动回收。与四个新测试断言一致。有效。

### 明确回归排查

- 裁定事项未违反：rating_avg 取首项（保留并有注释与测试）；`--expect-figures` 4≠6 仍失败（有测试）；单调度者契约仅文档化（ba-robust 追加说明），未改多写者行为；证据变更停止跳过路径未触及。
- test_install 移除 `MSYS` env 属测试侧配合探测路径，超时 60→120 无害。
- `write_pool` 未知 tier 序列化为 `None`（旧为 0）：任何外部按 `tier==0` 过滤 rejected 的旧消费者会把 unknown 误当 rejected。仓库内 `search/status_matches/stats` 均已迁移到 decision 语义，未见内部消费者受影响；外部脚本属保留边界。

### 结论

源码层面未发现新增阻塞问题；八个修复目标均有对应实现与测试，静态推演与断言一致。保留边界：ARIS dry-run 对已存在项目是否落锁不可见（建议补测试）、`has_raster` 相交判定的保守误报、tier=None 的外部兼容性。本人未运行测试，以上仅为代码阅读结论。