# GLM 研究工具意见：复现、修复与拒绝项

本机实现 agent 根据外部 GLM-5.3 的静态意见复现，没有把模型推断直接当成已证明问题。

## F1：普通检索词误作正则——采纳问题，修正描述和方案

修前实测 C++ 不抛错，却命中标题 C language；a(b 会裸 traceback。GLM 把 C++ 也概括为“必崩”不准确。gallery 使用同样正则接口。

修复：默认按字面关键词搜索，保留既有 keyword|keyword 同义词功能。需要正则时显式加 --regex；非法正则给简短错误并提示去掉该选项，不再显示 Python 堆栈。paper_pool search/stats 和 gallery 共用同一编译函数，CLI help 和模块使用说明写明了接口。

结果：C++ 不再命中普通 C；a(b 正常当字面检索；query? 不再命中不带问号的 query；agent|retrieval 仍然有效；显式 a.*b 正则保留。gallery 真实搜索函数在夹具中的返回 ID 与预期一致。

兼容说明：以前虽未文档化、但使用了正则语法的调用须加 --regex。已有文档中的竖线同义词调用保持兼容。没有把无效正则悄悄改为另一含义。

## F3：把 rating_avg 列表再求平均——拒绝

官方文档将 reviewer scores 与 *_avg 汇总字段区分；进一步实际抓取官方 ICLR 2024 文件前8条，仅保存评分字段作证据。8条的 rating_avg 都是 [均值, 总体标准差]，逐条复算一致。例如 rating 为 1;3;5，rating_avg 为 [3.0, 1.632993161855452]。现有取首项得到正确均值3；GLM建议再求平均会把均值和标准差混算成约2.3165。

所以不改为列表平均，也不能把 [N/A,5] 的第二项当有效评分。只修正注释，并增加真实结构回归，保留首项口径。

来源：[官方原始 ICLR 2024 数据](https://raw.githubusercontent.com/papercopilot/paperlists/main/iclr/iclr2024.json)；[官方 OpenReview 字段说明](https://github.com/papercopilot/openreview/blob/main/README.md)。实读与逐条复算证据在 research-rating-schema-evidence.json。这8条证明该建议不能普遍成立；不主张已穷尽每年每会所有schema。

## F4：缺少论文池时裸 traceback——采纳

修前通过真正 CLI 向不存在的 pool 路径调用 search，得到 FileNotFoundError 堆栈。修后检查文件并给出缺失路径及 fetch、build --output 的恢复命令。search 和 stats CLI 都验证非零退出、无 traceback、没有创建假池文件。

## 补查状态否定词

unaccepted 保留未知，不算录用；Not Accepted 和 Not accepted (Oral) 记拒稿，不会被 Oral 标签提升。已有 Not Oral、Not Spotlight、Withdrawn (Oral)、Reject (oral-nominated) 用例继续通过。

## 结果与范围

14项相关单测通过（包含之前10项和本轮新增4项）；git diff --check通过。证据为 research-glm-before.txt、research-glm-after.txt、research-rating-schema-evidence.json。

本轮只修改 tools/paper_pool.py、tools/gallery.py、tests/test_research_pool.py。未修改其它代理文件或 third_party。外部网络只用于读取官方字段证据，没有调用付费模型。
