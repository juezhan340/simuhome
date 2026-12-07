最后修改：2026-12-06 23:04（Asia/Shanghai）

# 6 Harmony材料索引与1129文档顺序

Harmony材料现已合并到1129，接在原有第5份CIDER文档之后。第6份是5页Harmony的本地Qwen1.7B简版复现，第7份是另一篇19页MCP版HARMONY的架构与实例梳理；两者属于不同作者的独立工作。

| 编号 | 文档 | 对应工作与状态 |
|---|---|---|
| 1 | [AdaHome：核心思想与轻量复现](./1_AdaHome_核心思想与轻量复现.md) | AdaHome范围与实验约定 |
| 2 | [AdaHome：从数据构建到执行评测的完整复现](./2_AdaHome_从数据构建到执行评测的完整复现.md) | AdaHome端到端简版 |
| 2.1 | [AdaHome：完整工作流、偏好闭环与原始调用](./2.1_AdaHome_三次调用的完整提示词与输出.md) | 两次电影需求的完整编排与偏好闭环，附首次三次完整提示词和输出 |
| 3 | [MiCU复现文档](./3_MiCU复现文档.md) | 设备规格token压缩验证的总说明 |
| 4 | [SAGE接入DeepSeek简化验证](./4_SAGE接入DeepSeek简化验证.md) | SAGE简版 |
| 5 | [CIDER本地Qwen4B简版复现](./5_CIDER_本地Qwen4B简版复现.md) | CIDER简版 |
| 6 | [Harmony本地Qwen1.7B简版复现](./6_Harmony_本地Qwen17B简版复现.md) | 已完成Handler、Agent、Controller三模块简版，三组各24轮 |
| 7 | [MCP版HARMONY架构与实例梳理](./7_HARMONY_MCP_论文说明.md) | 已按①—⑥梳理架构与电影夜实例，尚未复现 |

第6份对应的[5页英文原文](./6_Harmony_arXiv-2410.14252v2_EN.pdf)及[版本说明](./6_Harmony_原文与版本说明.md)一并保存。第7份对应的[19页英文原文](./7_HARMONY_MCP_IEEE-Access-2026_EN.pdf)及可检索TXT也已移入本目录。Harmony配图文件名同步改为6_Harmony前缀，仍保留SVG和PNG；模型调用与源码继续保存在项目根目录的harmony_lite_demo。

1130中仅保留原有[MiCU验证范围](../1130%20MiCU%20token压缩验证/1_验证范围与实验约定.md)和[MiCU训练评测拆分说明](../1130%20MiCU%20token压缩验证/2_围绕例子的训练与评测结果.md)，与本目录第3份对应同一轮MiCU实验。本次没有修改这些既有实验文档或重跑实验。

迁移前的Harmony材料完整归档在harmony_lite_demo/outputs/merge_backup_1130_harmony，原1205备份也保留。所有原文和配图在改名复制时逐文件核对哈希，随后同步修正文档与生成器链接。
