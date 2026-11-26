---
name: ba-robust
description: "BigAuto 错误鲁棒性：长实验与远程任务的续跑、超时、限速、暂停，以及会话中断后的交接。Use when the user says 续跑、断了、超时、限速、远程跑实验、后台任务、换个会话继续, or when any BigAuto stage launches long-running work."
---

# ba-robust：错误鲁棒性

> 路径约定：`third_party/`、`tools/`、`templates/`、`styles/`、`prompts/`、`data/` 相对 BigAuto 仓库根目录（安装时写在项目的 `.bigauto/root`；没有就取本 skill 软链接真实路径的上两级）；`Research/`、`Experiment/`、`Writing/`、`bigauto.yaml` 相对当前研究项目。

飞书「错误鲁棒性」一节目前为空（待补充）。这里先汇总上游已有的做法和 v1 实战踩过的坑，作为默认行为；规则以后按飞书补充为准。

## 上游已有

| 问题 | 用什么 |
|---|---|
| 长流程中途失败，续跑从哪开始 | `third_party/aris/tools/run_state.py`（规则见 `third_party/aris/skills/shared-references/resumable-runs.md`）：阶段状态区分 done（执行者写完）和 accepted（评审或确定性检查通过），续跑走到第一个非终态阶段 |
| 多种子 / 多配置实验排队、OOM 重试、残留 screen | `aris:experiment-queue` |
| 训练中 NaN、发散、GPU 空闲 | `aris:training-check`、`aris:monitor-experiment` |
| 会话上下文被压缩或换新会话 | `third_party/hero/skills/session-handoff`（准备交接 → 新会话按交接继续）；`third_party/aris/docs/SESSION_RECOVERY_GUIDE.md` |
| 长目标中途停滞 | `third_party/hero/skills/goal-pulse`（定时提醒推进） |
| 无人值守的看门狗 | `third_party/aris/docs/WATCHDOG_GUIDE.md` |

## v1 实战踩过的坑（2026-11-06，四篇稿件补实验时）

- 限速器不能在持有不可重入锁时休眠再递归，会死锁（表现为卡在固定请求数）。
- Windows 下 python 子进程调 ssh / scp 用管道做 stdout / stderr 会在 sshd 会话里挂死；改用文件句柄，stdin 设 DEVNULL。
- Windows 长任务不能用 Start-Process（随 SSH 会话被杀），也不能靠 schtasks /SC ONCE（一直排队）；要用保持住的 ssh 会话前台跑。
- 运行目录和原生记录目录是独占创建的，续跑必须换 attempt 后缀；不要覆盖已有目录。
- 默认 150 秒读超时会让慢模型触发熔断暂停；按模型实际延迟设超时，超时的位置标 unknown 后单独重发，并在正文写明。
- 监控脚本按进程名 pgrep 会误报；按保存的 pid 等待。

## 默认行为

1. 长任务一律后台运行，进度写到磁盘（进度文件 + 日志），不靠会话记忆。
2. 每个位置 / episode 的结果单独落盘。只有结果可读、校验通过且输入和配置一致时才跳过重跑。失败、unknown 和不完整结果保留原记录及原因，在新 attempt 目录续跑同一个位置 / episode。分别报告尝试次数与样本分母；仍未完成的样本保留在样本分母。阶段处于 done 时先补评审或确定性校验，accepted 后再跳过该阶段。
3. 有暂停文件机制：出现熔断时写暂停文件，人或执行者处理后移走再续跑。
4. 换会话前用 session-handoff 写交接；新会话先核对磁盘上的实际产物，再继续。

## 实验阶段的验收与续跑

ARIS 的 `accepted` 保存评审身份和回执标识，但不读取证据文件。实验阶段使用 `tools/experiment_review.py` 的 `accept` / `resume` 适配入口，绑定已保存的评审回执、主产物及冻结输入的 SHA-256；具体命令和回执格式见 [实验验收回执](references/experiment-review.md)。验收后文件丢失或改变时停止跳过，先核对变化并重新评审；不要自动重跑实验，也不要覆盖失败尝试。

文件检查只证明回执存在且证据未变，不证明回执中的身份真实或科研结论正确。真实评审回执仍须来自实际评审者；同家族的新上下文只能记为 provisional，不能冒充跨模型 accepted。旧的 accepted 若没有文件指纹，先回看已有证据补验收，不重新计算已完成的实验。

同一个 run 由一个调度者集中写状态；监控器返回观察结果，由调度者更新。当前接口不支持多个写者同时修改同一 run，Windows 上原子保存只能防止 JSON 写到一半，不能防止两个写者互相覆盖更新；多个独立实验使用各自的 run。
