未运行代码，仅按补丁可见证据复核。总体：修复目标基本落实，未见新增阻塞；保留若干边界。

有效点：
- 录用状态改为 `status_info` 判定，未知/拒稿/撤稿分离，`record_tier` 阻止 award 提升非接收；加载时迁移旧 tier，统计按当前状态分组，符合“未知保守统计”。
- 查询默认字面量、`|` 为备选，显式 `--regex` 才按正则；非法正则有明确错误。gallery 复用同一逻辑。
- 缺 pool 在 `load` 抛 `SystemExit` 并给 fetch/build 提示，无 traceback。
- `mean_rating` 仍取 `rating_avg[0]`，符合已裁定的 [mean,std] 契约。
- prose_scan 仅禁用词失败，防御句式与段末否定只列候选，真实负结果不会被自动拦截。
- fig_qa：嵌入图/位图不再因接近页宽被忽略；越界恒失败，边距可配置且校验非负有限；位图或无可提取文字进入 `needs_review`，退出码 1/2 区分清楚；4 图不能满足 expect 6。
- imagegen 锁记录 owner，冲突时不自动删锁并给人工恢复命令；成功/失败路径经 trap 清理自有锁。
- install：先预检 BigAuto/upstream 冲突，再做 ARIS dry-run 预检，均在任何项目写入和 root 指针之前；Windows 强制 `winsymlinks:nativestrict` 并做真实 symlink 探测；冲突测试覆盖不覆盖既有内容。

边界/非阻塞：
- install 预检与正式链接之间仍存在 TOCTOU；`link()` 已复查并失败，但失败后可能已有部分链接写入，不能整体回滚。单调度/交互安装场景可接受。
- 状态判定依赖英文关键词，无法覆盖所有上游自由文本；但未知默认保守，方向正确。
- `status_matches` 保留精确状态别名，旧查询如 `Submitted` 仍可用，属兼容行为。
- 宽图检测仍依赖 PyMuPDF 对 image/form/drawing cluster 的识别；直接绘制图形无嵌入画布时仍可能只能作 drawing cluster 或漏检，这是工具能力边界，不是本补丁新增回归。

结论：源码层面未发现新增阻塞问题；未见与裁定相冲突的回退。未运行测试，不能声称测试通过。