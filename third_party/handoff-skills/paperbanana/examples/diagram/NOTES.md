# Codex 适配流程示意图

最终图：`workflow.png`，1680×945，严格16:9；生成原图为 `candidate-3.png`，1672×941。它是当前 skill 的工作流示例，不是假称为 PaperBanana 原论文图。

## 内容与参考

科学/流程依据：用户任务描述；只读 `PaperBanana/README.md` 第32、43–47行描述 Retriever、Planner、Stylist、Visualizer、Critic 和迭代闭环。本适配将 Visualizer 显式替换为 `image_gen`，其余角色由同一 Codex 会话执行，不代表启动五个子代理。
图注：Reference-guided figure generation in the Codex adaptation of PaperBanana. Solid arrows denote the forward workflow; the dashed arrow denotes correction feedback.

检索命令：`python3 retrieve_refs.py --query "multi-agent pipeline architecture" --topk 3 --copy-to examples/diagram/refs`。
完整原始图注/推导标题/原图路径在 `refs.json`，以下三张都已调用 view_image 查看：

| ID | 来源标题（文件名推导） | 观察和取舍 |
|---|---|---|
| ref_160 | MASTER Enhancing Large Language Model via Multi-Agent Simulated Teaching | 横向流水线、浅蓝背景、细箭头；借鉴顺序连线，舍弃卡通人物和大面积色底 |
| ref_26 | AutoData A Multi-Agent System for Open Web Data Collection | 分区、模块边框、回路明确；借鉴层级分区，舍弃密集小字、粗箭头和机器人图标 |
| ref_307 | Wonder Wins Ways Curiosity-Driven Exploration through Multi-Agent Contextual Calibration | 左右结构、浅色功能区、虚实线并存；借鉴线型区分，舍弃阴影和复杂公式布局 |

这些图只用于本地参考检查，不把其中的模块/公式迁入本示例，也不宣称拥有它们的再发表许可。

## 提示词与候选自检

`generation_log.json` 保存3次调用的完整 prompt、真实原始工具路径和耗时；`workflow.spec.json` 保存最终 prompt、标签和边表。三个候选均是内置 image_gen 真实产物，未使用 API SDK。

| 候选 | 文字/边 | 风格检查 | 结论 |
|---|---|---|---|
| 1 | 5个标签均正确；4实线+1虚线方向正确 | 淡色填充有轻微渐变，边框较粗 | 未选；不能称完全符合扁平纯色要求 |
| 2 | 标签、下划线和边均正确 | 方角和细线更好，但纯色要求仍未完全满足 | 未选；具体失败为填充阴影仍残留 |
| 3 | Retriever / Planner / Stylist / image_gen / Critic 逐字正确 | 白底彩色边框，无玻璃质感、3D或多余装饰 | 选定；局部栅格抗锯齿/边缘细微阴影仍可能存在，不保证逐像素hex一致 |

逐边核验：Retriever→Planner→Stylist；Stylist↓image_gen；image_gen←方向指向Critic；虚线Critic沿下方折线→image_gen底部。模块共5个，实线4条，虚线1条，无数字/公式，无多余文字。全部候选逐张 view_image；最终导出及318/992px宽预览也逐张 view_image。

## 导出与单栏检查

原始 image_gen 忽略精确分辨率提示（2048×1152/1600×900），均返回1672×941，长边已超过1600。最终只做画布导出：将选中图全部原像素粘贴到1680×945白画布，左右各加4px、上下各加2px；没有裁切、拉伸、插值放大、重绘文字或箭头。保留原图用于比对。这只是消除比例取整误差，不提高原生分辨率。

84mm约96dpi的318px宽预览中5个标签可辨认，尤其image_gen下划线存在；300dpi的992px宽预览也通过。检查是屏幕近似，未做纸张打印。正式出版建议仍用170mm双栏；需要精确字号、纯线稿1000dpi或真正可编辑路径时改矢量路线。
