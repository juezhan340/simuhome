最后修改：2026-12-09 22:56（Asia/Shanghai）

# 6 Harmony材料索引与1129文档顺序

Harmony材料现已合并到1129，接在原有第5份CIDER文档之后。第6份是5页Harmony的本地Qwen1.7B简版复现，第7份是另一篇19页MCP版HARMONY的架构与实例梳理；两者属于不同作者的独立工作。

| 编号 | 文档 | 对应工作与状态 |
|---|---|---|
| 1 | [AdaHome：核心思想与轻量复现](../1_AdaHome_核心思想与轻量复现.md) | AdaHome范围与实验约定 |
| 2 | [AdaHome：从数据构建到执行评测的完整复现](../2_AdaHome_从数据构建到执行评测的完整复现.md) | AdaHome端到端简版 |
| 2.1 | [AdaHome：完整工作流、偏好闭环与原始调用](../2.1_AdaHome_三次调用的完整提示词与输出.md) | 两次电影需求的完整编排与偏好闭环，附首次三次完整提示词和输出 |
| 3 | [MiCU复现文档](../3_MiCU复现文档.md) | 设备规格token压缩验证的总说明 |
| 4 | [SAGE接入DeepSeek简化验证](../4_SAGE接入DeepSeek简化验证.md) | SAGE简版 |
| 5 | [CIDER本地Qwen4B简版复现](../5_CIDER_本地Qwen4B简版复现.md) | CIDER简版 |
| 6 | [Harmony本地Qwen1.7B简版复现](../6_Harmony_本地Qwen17B简版复现.md) | 已完成Handler、Agent、Controller三模块简版，三组各24轮 |
| 7 | [MCP版HARMONY架构与实例梳理](../7_HARMONY_MCP_论文说明.md) | 已按①—⑥梳理架构与电影夜实例，尚未复现 |
| 8 | [HomeGenii论文架构与端到端复现](../8_HomeGenii_论文架构与端到端复现.md) | 夜间任务贯穿检索、压缩、生成与原生HA验收 |
| 9 | [HomeGenii题目构建与多模型评测](../9_HomeGenii_题目构建与多模型评测.md) | 旧50题、新100题、全部模型结果与思考轨迹分析 |
| 10 | [On-Device LLMs：Qwen0.6B微调与纯CPU复现](../10_OnDeviceLLMs_Qwen06B微调与纯CPU复现.md) | 原文架构、联合命令与回复微调、F16/Q8/Q4及SVC对照、CPU计时与实例 |

论文PDF与可检索TXT统一收在`论文原文/`子目录，本文为辅助索引；1129根目录保留复现与分析文档。第6份对应的[5页英文原文](../论文原文/6_Harmony_arXiv-2410.14252v2_EN.pdf)及[可检索文本](../论文原文/6_Harmony_arXiv-2410.14252v2_EN.txt)一并保存；作者、版本和来源统一见[第6份主文档§8](../6_Harmony_本地Qwen17B简版复现.md#8-论文来源与本地版本)。第7份对应的[19页英文原文](../论文原文/7_HARMONY_MCP_IEEE-Access-2026_EN.pdf)及可检索TXT也已移入本目录。Harmony配图文件名同步改为6_Harmony前缀，仍保留SVG和PNG；模型调用与源码继续保存在项目根目录的harmony_lite_demo。

1130中仅保留原有[MiCU验证范围](../../1130%20MiCU%20token%E5%8E%8B%E7%BC%A9%E9%AA%8C%E8%AF%81/1_%E9%AA%8C%E8%AF%81%E8%8C%83%E5%9B%B4%E4%B8%8E%E5%AE%9E%E9%AA%8C%E7%BA%A6%E5%AE%9A.md)和[MiCU训练评测拆分说明](../../1130%20MiCU%20token%E5%8E%8B%E7%BC%A9%E9%AA%8C%E8%AF%81/2_%E5%9B%B4%E7%BB%95%E4%BE%8B%E5%AD%90%E7%9A%84%E8%AE%AD%E7%BB%83%E4%B8%8E%E8%AF%84%E6%B5%8B%E7%BB%93%E6%9E%9C.md)，与本目录第3份对应同一轮MiCU实验。本次没有修改这些既有实验文档或重跑实验。

迁移前的Harmony材料完整归档在harmony_lite_demo/outputs/merge_backup_1130_harmony，原1205备份也保留。所有原文和配图在改名复制时逐文件核对哈希，随后同步修正文档与生成器链接。
