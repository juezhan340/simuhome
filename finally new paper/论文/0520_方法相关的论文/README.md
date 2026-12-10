最后修改：2026-12-09 22:01（Asia/Shanghai）

# 0520_方法相关的论文

本目录汇总智能家居大模型、小模型、意图推理、设备编排、长期记忆、安全和数据飞轮等 20 篇独立论文。目录中实际有 21 个 PDF，因为 HomeFlow 同时保留了中文版和英文版；统计论文时按 20 篇计算。

```text
问题链
用户怎么说
  ├─ 显式、模糊、省略、无效指令
  ├─ 隐性意图与个性化偏好
  └─ 多设备编排、长期记忆与多轮执行
        ↓
系统怎么做
  ├─ 大模型提示、RAG、工具智能体和仿真环境
  ├─ 端侧小模型、量化、KV-cache、偏好适配
  └─ 可验证环境中的 SFT + RL 数据飞轮
        ↓
怎样证明可用
  成功率、执行正确性、延迟、成本、隐私、用户研究
```

## 建议阅读顺序

| 目标 | 顺序 |
|---|---|
| 先建立全景 | 02 Edge LLM 综述 → 04 VCU-LLM → 19 HomeFlow |
| 做意图与指令评测 | 01 MvTAP → 11 DS-IA → 12 MiCU → 13 PEC-Home → 15 PromptShield-Home |
| 做智能体与执行 | 09 Sasha → 18 SAGE → 17 TaskSense → 05 GenX |
| 做个性化与记忆 | 10 LLM 个性化 UX → 07 HomeLLaMA → 16 MemAura → 08 IoTGPT |
| 做设备操作推荐或训练 | 06 DevPiolt → 14 AdaHome → 19 HomeFlow |

## 逐篇概览

| # | 论文 | 解决的问题 | 方法与证据 | 对本项目的用途 |
|---|---|---|---|---|
| 01 | [TAP 规则用户意图预测](./01_2024-ESWA-User%20Intention%20Prediction%20for%20Trigger-Action%20Programming%20RulesTAP规则用户意图预测.no_watermark.zh-CN.mono.pdf) | 规则文本只体现“关空调”等显式动作，难以推出节能、安全、舒适等隐性意图 | 用用户图、功能描述文本和知识图谱三个视图学习 TAP 表示，再用 Transformer 做多标签意图分类。IFTTT 去重后 1,923 条规则，准确率 76.79% | 适合做“动作背后意图”的标注和推荐；提醒规则数据存在长尾与类别不平衡 |
| 02 | [Edge LLM 综述](./02_2026-CCF%20TPCCI-Edge%20Large%20Language%20Models%20A%20Comprehensive%20Survey边缘大语言模型综述.no_watermark.zh-CN.mono.pdf) | 云端大模型有延迟、成本和隐私问题，边缘设备又放不下完整模型 | 系统梳理 PEFT、联邦学习、量化、剪枝、蒸馏、高效注意力、KV-cache、投机解码与边缘推理系统 | 作为端侧技术地图使用；它不是实验论文，更适合建立术语和方案分类 |
| 03 | [HomeGenii](./03_2026-IMWUT-HomeGenii%20Retrieval-augmented%20Generation%20of%20Enhanced%20TAP%20Rules检索增强生成增强型TAP规则.no_watermark.zh-CN.mono.pdf) | 普通用户不会写带条件、计算和 API 调用的增强 TAP 规则 | 构建规则库，采用先聚类后检索、规则压缩、自动校验与自纠错。生成准确率约 84%，相对无 RAG 宣称提升 70% | 规则生成的强基线；重点看规则 schema、检索粒度与可执行性验证 |
| 04 | [VCU-LLM](./04_2026-IMWUT-VCU-LLM%20Prompt-efficient%20On-device%20LLM%20for%20Vague%20Command%20Understanding设备端模糊指令理解的高效LLM%20-%20副本.no_watermark.zh-CN.mono.pdf) | 端侧模型处理“有点闷”“太亮了”等模糊指令时，完整设备上下文会拖慢推理 | 设备知识检索压缩 prompt，自建 4 万多条指令—控制计划对，使用 LoRA 与定制 KV-cache。计划质量提高 43.3%，延迟降低 8.44 倍 | 端侧控制计划的核心基线；可参考设备上下文筛选和计划评价方法 |
| 05 | [GenX](./05_2026-IMX-GenX%20Device%20Orchestration%20for%20Multimodal%20Generative%20Experiences面向多模态生成体验的设备编排.no_watermark.zh-CN.mono.pdf) | 多设备体验编排需要感知环境、选择输出模态并生成可执行控制 | VLM 感知环境，生成体验描述，编排设备并实时生成执行代码；用阅读和餐饮场景及 16 人研究验证 | 适合研究跨模态设备编排；摘要层面的量化证据少于其他系统论文 |
| 06 | [DevPiolt](./06_devise小米推荐2511.14227v1.no_watermark.zh-CN.mono.pdf) | 设备操作推荐要处理多设备顺序、长期偏好和低质量建议 | 在设备操作数据上预训练、微调，再做 DPO 偏好对齐和置信度曝光控制；基于小米数据约 9,000 次交互并在线部署 | 适合对照真实产品中的设备操作推荐、偏好对齐和线上指标 |
| 07 | [HomeLLaMA](./07_2025_IEEE_Privacy-Preserving-Personalized-Smart_隐私保护个性化智能家居_中.pdf) | 云端个性化会暴露用户指令、配置和家庭结构 | 本地微调定制小模型，可选加密保护云服务；提出 DevFinder 评测，并用约 100 名用户研究 | 端侧隐私与个性化方案；需要区分本地执行、可选云上传和模型规模口径 |
| 08 | [IoTGPT](./08_2025_ACM-CHI_LLMs-Efficient-Personalized-Smart-Home_大模型高效个性化智能家居_中.pdf) | 大模型非确定性、延迟和成本高，难以支撑可靠且个性化的自动控制 | 将任务分解为可复用子任务，加入分层任务知识与设备无关偏好；在 SmartThings 原型中评估 | 适合研究“缓存可复用子任务”以降低反复调用 LLM 的成本 |
| 09 | [Sasha](./09_2024_ACM-CCS_Sasha-Creative-Goal-Oriented-Reasoning_Sasha创意目标导向推理_中.pdf) | “让这里舒服一点”等开放目标需要联想设备、空间和用户偏好 | LLM 将目标转成设备动作与例程，迭代补全计划并减少无关设备幻觉；包含测试家庭和用户研究 | 模糊目标到例程的代表工作；也常被后续端侧和记忆系统作为基线 |
| 10 | [LLM 个性化智能家居体验](./10_2024_arXiv_LLM-Personalized-User-Experience-Smart-Homes_智能家居个性化体验_中.pdf) | 预定义自动化覆盖不了不同家庭的罕见需求 | 将用户偏好和自然语言表示纳入 LLM 规划，比较不同提示与表示；报告较小型本地模型在带偏好时效果更好 | 适合借鉴偏好注入方式，以及“JSON 与自然语言表示”的对照 |
| 11 | [DS-IA](./11_2026_arXiv_Proactive-Rejection-Grounded-Execution-Intent-Analysis_双阶段意图分析范式_中.pdf) | 直接执行可能控制不存在设备，过度澄清又会打扰用户 | 第一阶段用当前家庭状态过滤无效指令，第二阶段按房间、设备、能力逐级验证后执行；在 HomeBench、SAGE 上评估 | 适合设计“拒绝、澄清、执行”三类动作和无设备幻觉约束 |
| 12 | [MiCU](./12_2026_arXiv_MiCU-End-to-End-Command-Understanding_端到端指令理解_中.pdf) | 通用 LLM 缺家居领域数据，难以稳定理解模糊指令 | 从真实日志合成 5 万条 DevCmd 样本，通过课程学习、CoT-SFT 和 RL 训练 Qwen3-4B，并提供 token 压缩模式 | 适合参考真实日志合成数据的流程，以及小模型领域后训练 |
| 13 | [PEC-Home](./13_2026_arXiv_PEC-Home-Progressively-Elliptical-Commands_渐进省略指令解读_中.pdf) | 对话中用户会不断省略表达，同时存在多用户指代和偏好变化 | 构建四级省略指令模拟数据集，比较多模型的零样本、ICL 与 RAG；结果表明省略程度越高越难 | 适合补“前文和用户身份共同解释指令”的评测维度 |
| 14 | [AdaHome](./14_2026_arXiv_AdaHome-Adaptive-Assistant-Small-Language-Models_自适应小模型助手_中.pdf) | 复杂推理链和云端部署不适合资源受限的长期家庭使用 | 按意图复杂度路由到简单提示或轻量推理组件，并用用户反馈做偏好适配；直接指令成功率 86.7% | 适合设计多档本地推理与低成本长期个性化 |
| 15 | [PromptShield-Home](./15_2026_arXiv_PromptShield-Home-Prompt-Injection-Defense_多模态提示注入防御_中.pdf) | 视频、屏幕文字和旁人对话可能被误当成用户命令，导致误执行 | 比较检测器、单多模态 LLM 和多代理协调，同时报告不安全执行率与安全完成率 | 安全评测不能只报总准确率；要分开“错误执行”和“漏掉真紧急指令” |
| 16 | [MemAura](./16_2026_ACM-IMWUT_MemAura-Structured-Context-Memory-Personalized_结构化上下文记忆_英.no_watermark.zh-CN.mono.pdf) | 个性化需要长期记忆，但原始设备日志过长且缺少结构 | 记忆图保存设备、行为和用户关系，周期模式预测器补时间先验，画像支持增量更新和遗忘；轻量本地模型最高 95% | 长期记忆和个性化评测的主要参考；要区分准确率与个性化率 |
| 17 | [TaskSense](./17_2025_ACM-SenSys_TaskSense-Translation-Heterogeneous-Sensors_异构传感器任务翻译_英.no_watermark.zh-CN.mono.pdf) | LLM 不知道异构传感器的真实能力和数据依赖，难以形成可执行任务链 | 把传感器能力翻译成 LLM 可理解的语言，再规划、检查依赖并动态执行；覆盖 60 多个 API 和 170 项任务 | 适合研究设备能力描述、工具依赖和动态重规划 |
| 18 | [SAGE](./18_2023_ACM-CHI_SAGE-Smart-Home-Agent-Grounded-Execution_SAGE智能家居代理落地执行_中.pdf) | 通用 LLM 缺具体用户、家庭和设备知识 | 通过工具和提示树控制离散行动，覆盖长期记忆、用户澄清、按需读取 API、照片消歧和持久监控；50 项任务 | 工具型智能体的核心参考；需注意文件名年份和会议标注应回到正式元数据核实 |
| 19 | [HomeFlow 中文版](./19_2026_arXiv_HomeFlow-Data-Flywheel-Smart-Home_数据飞轮智能家居训练_中.pdf) / [英文版](./19_2026_arXiv_HomeFlow-Data-Flywheel-Smart-Home_EN.pdf) | 真实家庭交互数据昂贵，纯文本合成轨迹又未必物理可执行 | HomeEnv 提供状态与动作验证，蓝图生成任务，MCTS-Flow 扩展轨迹，再做 SFT + 在线 RL；4B/8B 模型在自建 1,678 实例基准上训练 | 仿真、数据生成、训练和评测闭环的核心参考；英文版是同篇副本，不重复计数 |
| 20 | [集中式任务规划与动态设备协作](./20_Centralized_Task_Planning_中文.pdf) | 复杂自然语言指令需要多设备协调 | 中央规划生成结构化任务，设备智能体在运行时动态协作；使用开源模型，构建60个不同复杂度场景 | 适合比较“先统一分解任务，再由设备协作执行”的多智能体编排；高复杂度协调仍有困难 |

## 横向判断

```text
看懂用户
  MvTAP 补隐性意图
  PEC-Home 补渐进省略
  MiCU / VCU-LLM 补领域小模型
  DS-IA 补拒绝与执行前验证

做对控制
  Sasha / SAGE 提供目标推理和工具执行骨架
  TaskSense 补设备能力与传感器依赖
  GenX 补多模态体验编排

长期使用
  HomeLLaMA / AdaHome 做本地个性化
  MemAura / IoTGPT / DevPiolt 做记忆、复用与偏好
  HomeFlow 把仿真、轨迹生成和强化学习连成闭环

守住边界
  Edge LLM 综述给出端侧压缩和推理工具箱
  PromptShield-Home 说明总准确率会掩盖误执行和漏执行
```

## 引用与版本注意

文件名是整理时的工作名，不保证逐字符等于正式题名。引用前应回到论文首页、DOI 或正式出版页核对作者、venue 和年份。尤其包括 DevPiolt 的拼写、SAGE 的出版状态，以及若干仍以 arXiv 版本保存的 2026 年论文。

本 README 是入口索引。深入数值、实验设置和图表解读见同目录的 `方法类论文总结.md` 与 `方法类论文分类对比.md`。
