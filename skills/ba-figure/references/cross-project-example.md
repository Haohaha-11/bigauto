# 跨项目示例：PiVoT 引用核验图

这次从长视频时序检索切换到引用核验。图要让读者看懂，文本里有反证和根本找不到证据是两种不同的判定。

```text
读 PiVoT 的方法和已发布示例
  --> 搜 citation / attribution / faithfulness / fact verification
  --> 看画廊的 SelfCite 和论文原图里的 FActScore、MiniCheck、ALCE
  --> 选 SelfCite 的证据行高亮 + FActScore 的逐项对齐
  --> 把两张图作为视觉输入，并附 PiVoT 的真实案例
  --> 核对引文、判定和模型与代码的分工，局部修正
```

- **为什么选这两张。** SelfCite 直接标记具体证据句，适合让读者对回原文。FActScore 将原子陈述与逐项判定对齐，适合让读者横向比较。MiniCheck 和 ALCE 更适合参考任务入口和生成流程。 [SelfCite，画廊 icml2025-1360](https://proceedings.mlr.press/v267/chuang25a.html) · [FActScore Fig. 1](https://aclanthology.org/2023.emnlp-main.741.pdf#page=1)
- **本项目内容从哪里来。** 用 PiVoT 的发布示例核对三种判定：8192 与出处中的 4096 冲突，1000 页得到支持，WAL 的速度主张在给定材料中缺证。前两条引文按源段落及偏移核验，缺证项无引用。 [PiVoT 示例请求](https://github.com/Haohaha-11/PiVoT/blob/main/examples/request.json) · [示例输出](https://github.com/Haohaha-11/PiVoT/blob/main/examples/response.json)
- **局部复核。** 成图中保留逐行证据与判定。用一次局部编辑改正项目名称及底部说明：模型返回句子 ID 和关系标签，代码逐字切出证据并从关系导出判定。
