# 实验验收回执

用于 ba-pilot、ba-main-exp、ba-findings、ba-support-exp 的已完成产物；ARIS 继续负责创建运行、记录执行状态和尝试。创建运行时写实际 `--executor`，不要让 Codex 执行沿用默认 Claude 身份。

由真实评审者保存 JSON 回执。下例仅说明字段，哈希必须从实际文件计算，`reviewer` 必须写实际模型或确定性检查器；不得把模型评审伪装成 `deterministic:`。确定性检查通过只能支持它检查的文件/指标，不能替代科学结论的独立评审。

```json
{
  "run_id": "study-01",
  "phase": "pilot",
  "verdict": "yes",
  "reviewer": "实际评审模型",
  "evidence": {
    "Experiment/pilot/p01/PILOT.md": "该文件的 SHA-256",
    "Experiment/pilot/p01/protocol.json": "该文件的 SHA-256",
    "Experiment/pilot/p01/results.json": "该文件的 SHA-256"
  }
}
```

`evidence` 必须覆盖本阶段主产物、评审读取的结果与冻结协议/数据/配置；工具会核对列出的文件及主产物，无法自动猜出遗漏的实验依赖。路径相对研究项目根目录。回执应保存在项目内独立文件，不把自身列入 evidence。partial/no 先补证据或收窄结论，再重新评审。

```text
python <BigAuto仓库>/tools/experiment_review.py accept <项目> study-01 pilot Experiment/pilot/p01/review.json
python <BigAuto仓库>/tools/experiment_review.py resume <项目> study-01
```

`accept` 不提供 force；阶段未完成、同家族自评、回执缺失、文件变化都会拒绝。`resume` 只跳过文件核对仍通过的 accepted 和明确 skipped；done/failed/provisional 返回为待处理阶段。错误时保留原状态及文件，先修证据关联或补评审。此工具不负责启动训练、改数据、批准统计检验或选择正文 findings。
