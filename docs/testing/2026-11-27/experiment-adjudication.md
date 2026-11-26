# 外部 Kimi K3 意见 F1 / F2 / F8 的本机裁定

日期：2026-11-27（北京时间）。我是本机验证 agent，本报告不是外部 Kimi 的补充回答。

核验对象是原仓库 `C:\Users\user\Documents\Codex\2026-11-20\nin\work\bigauto-figure-update`，实际 HEAD 为 `fd0dbd583185c921ba23ce1f4dfd369ab76a32b6`。未使用 11 月 26 日工作副本；未修改源码或真实研究项目。所有状态写入均在自动清理的临时目录完成。

外部意见来自 `retry-kimi-k3.md`。本轮通过真实 Python API 和 CLI 复现，完整输出在 `experiment-counterexamples.json`，可重跑脚本为 `verify_experiment_findings.py`。测试里的 `codex` / `gemini` 是合成身份字段，未调用这些外部模型，也不把夹具当真实独立评审。

| 意见 | 裁定 | 建议 |
|---|---|---|
| F1：证据变化导致 resume 失败，成为死路 | 错误退出属既定拒绝放行设计；“死路”不成立，已实测补评审后继续 | 不改 exit 1 为 exit 0；可窄补阶段名与下一步提示 |
| F2：空 artifact 可接受；换主产物可静默跳过 | 两个触发路径都没有复现误放行，实际接口已阻挡 | 不按外部建议扩展 handle；可改空主产物报错使其更明确 |
| F8：Windows 双写可能丢状态 | 在刻意制造的双写条件下复现，但超出明确单写者契约 | 不给适配层加不完整的锁；记录单写者边界，全面并发支持另行设计 |

## F1：错误退出可以恢复，不应为了返回 JSON 而假装成功

**怎么测：** 建立 `pilot → main` 两阶段夹具，pilot 的 A.md 和 B.md 都写进回执，合法验收后改动 A.md，再通过 CLI 执行 `resume`。

**实际输出：** 退出码 1，stdout 为空，stderr 为 `未通过：证据已改变，需要重新评审：A.md`。持久化状态与错误前完全一致。

**恢复验证：** 在夹具中模拟已完成一次新评审，另存 `review-v2.json`，显式调用 `accept` 成功；随后 `resume` 返回 main/pending，退出码 0。这证明程序具备恢复入口，没有必须删状态或重跑实验才能走出的死路。这里“新评审”仅为接口夹具，不代表实际模型评过证据。

**为什么不采纳原修法：** `skills/ba-robust/references/experiment-review.md` 明说文件变化拒绝、错误保留状态，先修证据关联或补评审。它只承诺 done/failed/provisional 返回待处理阶段，没有承诺损坏 accepted 自动变成成功返回。将失效证据改为 exit 0/stale 会改变既定调用契约；用户或工具若只检查退出码，反而容易把未通过当作成功。

**可以窄改的地方：** 当前错误已经点名文件 A.md，并要求重新评审，但不直接带 `run_id=fixture / phase=pilot`。多阶段项目共用文件时，错误可补成“运行 fixture、阶段 pilot：证据 A.md 已改变；保留状态，核对变化后用新回执重新验收”。保留非零退出与不自动降级、不自动重跑的语义。此轮仅建议，未修改。

## F2：外部论证忽略了 set_status 会同时撤销当前 accepted 状态

**场景一：未登记 artifact。** 调用 `set_status(..., "done")`，不传 artifact；提交含真实 A.md/B.md 的 yes 回执。CLI `accept` 返回 1，报“证据路径不能为空”；阶段仍为 done，artifact 为 null，没有接受。这与外部标题“空 artifact 阶段可被验收”相反，也与外部正文中承认的实际拒绝行为一致。

报错可以更直白地说“阶段 pilot 尚未登记主产物”；这属于诊断体验问题，不是误放行漏洞。

**场景二：已接受 A，改成旧回执也列出的 B。** 初始 A.md 为主产物，回执同时包含 A.md 和 B.md，先正常验收。之后调用真实接口 `set_status(..., "pilot", "done", artifact="B.md")`。新状态是 done/B.md；CLI `resume` 返回 pilot/done，要求处理当前阶段，没有进入 main，也没有报告完成。

另外直接尝试 `set_status(..., "accepted", artifact="B.md")`，接口抛 ValueError：accepted/provisional 必须经过专门的评审入口。因此不能靠外部建议的 `set_status --artifact` 路径，既改主产物又保留 accepted。CLI 也要求显式传入 status，不存在只改 artifact 而不改 status 的公开 set 子命令。

**保留观察：** 上游 `set_status` 不清空历史 `acceptance_status`、reviewer 和 verdict_id，所以返回对象可同时含权威 `status=done` 与历史 `acceptance_status=accepted`。目前 `experiment_review.resume_point` 读取的是 `status`，实测没有绕过。消费者若误读历史字段会产生另一种问题，但本次没有发现这样的消费者，不能据此把 F2 判成已复现。此轮不改 third_party。

**裁定边界：** 明确 `skipped` 本来就是显式跳过，直接手改状态 JSON 也不是上述正常变更路径。这些不能作为外部给定触发条件下的反例。若后续引入不撤销 accepted 的单独“换主产物”接口，再为它设计冻结路径约束。

## F8：双写风险真实，但只给适配入口加锁不是完整修法

**怎么测：** Windows 环境中实际 `run_state.fcntl is None`。在临时运行里创建 one/two 两阶段，通过两个线程分别调用真实 `set_status`。仅在内存里给 `_load` 加 barrier，强制两者先读到同一旧快照后再保存；没有修改上游文件，也没有改写 mutation API。这是刻意控制调度的压力反例，不能推断日常触发频率。

**实际结果：** 两次 API 调用均返回成功，最终 JSON 可正常解析，但只有一个阶段为 done，另一个仍 pending。证明原子替换能防止半份 JSON，不能避免两个独立写者覆盖更新。

**为什么本轮不加锁：** 上游模块说明和锁注释都明确“一轮由一个 orchestrator 写状态”，适配器 docstring 也写 `One orchestrator owns each ARIS run`。外部例子把只读 resume 与写状态并列，但 resume 自身不写状态；真正的丢更新需要两个写操作。即使给 `experiment_review.accept` 加 Windows 锁，监控器直接调用上游 `set_status` 仍不会遵守这把锁，无法获得对外宣称的并发保证。

**裁定：** 记录为已验证的单写者边界，不是现有受支持流程中必须修补的半截锁漏洞。当前运行须由一个调度者集中写状态，监控器提交观察结果而不直接竞争写同一 run。若要正式支持多写者，必须让所有写入口共享同一事务/锁协议并回归整套状态 API；这超出本次不改 third_party 的窄修范围。

## 复跑与证据

运行 `python D:\learning\bigauto-provider-review-20261127\verify_experiment_findings.py`，会重建临时夹具并覆盖本报告旁的 JSON。该脚本包含四组真实执行断言：F1 拒绝与显式恢复、F2 空主产物拒绝、F2 换主产物返回待处理、F8 强制双写丢更新；本次全部通过。

JSON 原样保存 CLI 退出码、stdout/stderr、状态前后快照和并发限制结果。源码未改，因此本轮不声称修复了三项问题，也不把反驳外部意见写成新的功能成绩。
