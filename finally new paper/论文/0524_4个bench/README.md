# 0524_4个bench

本目录含 4 篇独立智能家居 benchmark 论文，实际有 5 个 PDF，因为 SMH-Bench 同时保留了中文版和英文版。四篇共同回答：大模型能否在设备、环境状态、无效指令和时间约束都存在的真实家庭里可靠执行任务。

```text
HomeBench
  大量设备 + 单/多设备 + 有效/无效指令
        ↓
SimuHome
  基于 Matter 的可执行模拟器 + 时间/调度约束
        ↓
SMH-Bench
  有状态 HomeEnv + 环境复杂度分层 + 工具交互
        ↓
PersonalHomeBench
  长期上下文 + 用户偏好 + 部分可观测 + 工具调用
```

## 逐篇概览

| # | 论文 | 核心问题 | 构造方式 | 关键发现 | 适合借鉴 |
|---|---|---|---|---|---|
| 01 | [HomeBench](./01_2024_ACM-CHI_HomeBench-Evaluating-LLMs_HomeBench大模型评估_中.pdf) | 模型是否能处理多设备组合和不可执行指令 | 100 个家庭场景、17 万以上指令、5 类任务，每个场景至少约 47 台设备；评测 prompt、ICL、RAG、LoRA | 最佳整体 DeepSeek-R1 为 56.39 SUCC / 40.96 F1；GPT-4o 在多设备无效任务上成功率 0.0% | 设备规模、有效/无效指令矩阵和多设备组合；证明普通 RAG 不必然提升 |
| 02 | [PersonalHomeBench](./02_2026_arXiv_PersonalHomeBench-Personalized-Eval_个性化智能家居评估_英.no_watermark.zh-CN.mono.pdf) | 模型能否使用长期记忆、人物偏好和工具完成个性化任务 | 角色、设备、记忆和可选视频接地；反应式任务为 IG/CF/MC，主动式任务为 FR/PG；比较纯上下文与工具型 agent | 从“信息直接给全”切到工具调用后显著下降，计划有效性尤其脆弱；更大模型不能自动解决工具交互 | 个性化、部分可观测、工具调用和计划有效性；适合构建长期用户记忆评测 |
| 03 | [SMH-Bench 中文版](./03_2026_arXiv_SMH-Bench-Environment-Grounded_智能家居环境推理基准_英.no_watermark.zh-CN.mono.pdf) / [英文版](./03_2026_arXiv_SMH-Bench-Environment-Grounded_EN.pdf) | 静态 API 评测无法验证动态家庭状态和组合推理 | HomeEnv 有状态模拟器，1,100 个任务、7 大类，环境从 8 台到 135 台设备；比较直接推理与 ReAct 工具交互 | Gemini-3.1-Pro 最好，EIA 85.2%、DR 83.5%；自动化/个性化调度 TC4 仍只有 64%；环境越复杂性能越低 | 有状态动作验证、环境复杂度分层、直接推理与工具交互双协议 |
| 04 | [SimuHome](./04_2025_arXiv_SimuHome-Smart-Home-Agents_智能家居代理_英.no_watermark.zh-CN.mono.pdf) | agent 是否会先检查状态，并处理时间依赖、设备约束和隐式意图 | 基于 Matter 的可加速时间模拟器、13 个工具、600 个回合、12 类查询；统一 ReAct 驱动 11 个 agent | 最强 GPT-4.1 总成功率仅 54%；显式命令较易，隐式和不可行时间任务最差 | 时间推进、设备内部约束、不可行任务和无 GUI 自动化模拟器设计 |

## 横向比较

| 维度 | HomeBench | SimuHome | SMH-Bench | PersonalHomeBench |
|---|---|---|---|---|
| 多设备规模 | 强 | 中 | 强 | 可扩展 |
| 不可行指令 | 核心 | 核心 | 覆盖 | 部分 |
| 时间与状态演化 | 弱 | 强 | 强 | 强 |
| 可执行模拟器 | 有 | Matter 模拟器 | HomeEnv | PersonalHomeTools |
| 个性化与长期记忆 | 少 | 少 | 部分 | 核心 |
| 工具型 agent 评测 | 较少 | ReAct | DR 与 EIA | 纯推理与工具型 agent |

## 四个共同结论

```text
1. 单设备、显式指令已经不够难
   多设备组合、设备功能不匹配和不可执行目标才是稳定短板

2. “先查状态再行动”没有解决
   模型常见失败是环境感知错误、工具参数错误和行动前验证不足

3. 环境复杂度会系统性放大错误
   设备、房间、历史和约束越多，模型与工具链误差越容易累积

4. 总成功率会隐藏问题
   需要同时报告安全完成率、错误执行率、拒绝率和计划有效性
```

SMH-Bench 的英文 PDF 与中文 PDF 是同一论文，不重复计数。引用前仍需以论文首页或正式出版页核对当前标题、作者和发表状态。
