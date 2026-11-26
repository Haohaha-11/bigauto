# F3 论文池状态误判：本机复现与修复

来源：外部 provider 的 KimiK3 对 fd0dbd5 的静态审查。以下反例和测试由本机实现 agent 实际运行，不代表 Kimi 执行过测试。

## 这一部分做啥

把论文池中的状态转换成筛选、排序和统计依据，供初步选题查看会议版图和挑选 Oral/Spotlight 参考。

## 输入和预期输出

输入论文的原始 status、award、旧版 pool 的 tier 等字段。输出应区分录用、拒稿、撤稿、未知；Oral 筛选应只取明确口头展示，待审和未知仍可检索但不计录用，也不能混进拒稿均分。

## 实际发现的问题

在未修复源码上运行9条合成论文状态：Submitted、Under Review、空、Oral、Not Oral、Reject (oral-nominated)、Withdrawn、Poster、Accept (Spotlight)。accepted 被算成7，应为3；Oral筛选返回3条，其中2条不是Oral；撤稿与拒稿一起计算拒稿均分。旧pool已经存下错误tier，所以只修改建库函数不足以修复现有用户数据。

原始修前输出：research-before.txt。

## 怎么修复

- 增加统一状态解析，未知返回空tier；拒稿和撤稿分别识别。
- 正向展示标签使用词边界，额外处理 not/non/no 否定及 nominated/candidate 语境，不能只抄审查建议的词边界正则。
- 录用后的award可提高质量档位，但award不能把拒稿、撤稿或未知变成录用。
- 读取旧pool时根据保留的status和award重算tier，不相信旧tier，也不改写原pool文件。
- search按新状态筛选和排序；stats单独列rejected、withdrawn、unknown，拒稿均分不混撤稿。oral+spot严格计明确Oral/Spotlight，不把其他奖项当口头报告。
- 保留原始status和所有未知记录；增加finding单数标签。Highlight归正式展示档位2是对现有会议标签的语义推断，本轮未访问线上来源核验。

## 修复后结果

相关10项测试全部通过（原6项、新增4项）；新的回归包含18种左右状态子用例、实际gzip旧池读取、search筛选/排序、stats分组均分、缓存建库与award不越级。

同一9条夹具现在统计为：总9、accepted 3、oral+spot 2、rejected 1、withdrawn 1、unknown 4。Oral筛选只剩1条。即使旧池每条错误地写tier=3，仍得到正确结果；不带status筛选仍返回全部9条，未知论文未消失。

测试证据：research-after.txt；源码 tools/paper_pool.py 的 status_info、tier、record_tier、status_matches、load、search、stats；测试 tests/test_research_pool.py 的 ResearchStatusRegressionTests。git diff --check通过。

## 真实池的覆盖变化

对仓库自带论文池实际读取后，无法从明确录用标签确定的paperlists状态按unknown保留：Main、Industry、Top-25%、Top-5%、System Demonstrations、Journal、Award Candidate、空值。它们过去因默认tier=1被自动计入录用；本轮不根据旧tier倒推。详细venue/status/source数量见research-real-pool-unknown.json。这会降低旧版报表中的accepted数，但不会移除原始论文；需要会议特定统计时再核实这些标签含义。

无联网、无付费API调用、未修改third_party、未重建随库论文池。只改tools/paper_pool.py和tests/test_research_pool.py。
