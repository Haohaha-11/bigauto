# BigAuto 2026-11-26 测试与修复

[阅读完整逐部分报告](BigAuto逐部分测试报告.md)。报告按15个环节及安装说明：做什么、输入与预期输出、发现的问题、修复方式、复测结果。

本轮基于 `321b103`，3个子agent分工，主agent汇总和交叉检查。合并回归48项全部通过，0失败、0跳过；27个源码/测试/模板文件修复。结果日志是本轮实测历史，模型驱动环节的规则审查不算端到端执行成绩。

- [合并回归日志](final-regression.txt)与[检查汇总](final-checks.json)
- [改动清单及写入哈希](applied-changes.json)与[修复补丁](bigauto-20261126.patch)
- [研究部分](research.md)、[实验部分](experiments.md)、[写作图表](writing-visuals.md)
- [安装与总控](install-orchestrator.md)、[独立总控审查](orchestrator-review.md)
- [离线Wiki检查结果](research-wiki-smoke.json)与[合成夹具](research-wiki-fixture/)

从仓库根目录运行自动化回归：

```bash
python -m unittest discover -s tests -v
python tools/check_refs.py
```

Python环境需要Pillow与PyMuPDF；shell用例需要Git Bash，Windows安装用例需要原生符号链接权限。缺Git Bash可能跳过shell用例，不能把跳过计为通过。本次Windows实测未跳过任何用例。

日志中的本机路径已替换为 `<tested-checkout>`、`<original-checkout>`、`<test-reports>`、`<TEMP>` 或 `<PYTHON_ENV>`，退出码和测试结果保持原样。原文件备份与本机回写工具留在本地；Git历史保留修复前版本，不把这些机器维护文件再装进仓库。

`research-wiki-smoke.py` 是历史运行脚本：它假设工作目录是隔离工作区的 `repo/`，同级有 `reports/`。如复现它，请使用新建的同布局临时目录；不要在已有研究项目中运行。夹具中的标题、作者和DOI均为显式合成测试数据，不是真实文献。

未重新执行真实GPU实验、付费模型提案/评审、生图审美比较、完整论文编译或投稿；各环节的未覆盖范围见完整报告。
