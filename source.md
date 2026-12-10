最后修改：2026-12-09 22:36（Asia/Shanghai）

# source.md

基础清单由 `_tools/update_source.py` 生成于2026-11-13；第1～3节体积保留该次快照。轻量复现目录与排除项见第5节（2026-12-09补充On-Device LLMs）。

仓库只跟踪下面第一张表里的目录；第二、三张表里的内容不入库，只登记来源与体积。

## 1. 本仓库跟踪的目录

| 目录 | 用途 | 大小 | 文件数 | 最后修改 |
| --- | --- | --- | --- | --- |
| `finally new paper` | 论文讨论与设计文档、benchmark 与方法论文整理、架构图 | 221.1 MB | 353 | 2026-11-11 |
| `ha_mcp_server` | v1 MCP server（冻结，论文主实验口径） | 0.3 MB | 91 | 2026-09-18 |
| `ha_mcp_universal` | v2 MCP server：通用化接入，8 个统一语义工具 | 1.0 MB | 153 | 2026-10-10 |
| `simuhome_mqtt_publisher` | MQTT 接入工程：broker 配置、发布器、实体改名脚本 | 7.8 MB | 44 | 2026-10-10 |
| `old_simuhome_bridge_project` | 已退役的 SimuHome×HA 桥接工程（compose.yaml 历史版本） | 0.7 MB | 12 | 2026-06-21 |
| `deploy` | 部署文档组（MCP / 沙盒 / 米家三层）与通用版 HA compose | 0.0 MB | 6 | 2026-10-10 |
| `_tools` | 本地工具与探针：一键拉起脚本、MQTT broker 包（安装包与 wheels 不入库） | 29.9 MB | 38 | 2026-11-13 |
| `context` | 跨会话上下文与笔记 | 0.1 MB | 7 | 2026-09-17 |

表 1 的体积是磁盘占用；实际入库的内容不含 `.venv`、`.env`、PDF、安装包与 wheel，
这些被忽略的文件在第 3 张表里登记。

## 2. 不入库的外部目录（登记）

| 目录 | 用途 | 大小 | 文件数 | 自带仓库 | 远端 / 版本 |
| --- | --- | --- | --- | --- | --- |
| `oldmcp` | 已废弃的早期 MCP 实验（代码与文档，仅存档，不参与研究） | 75.4 MB | 6381 | 否 | (无版本信息) |
| `ha_core_official` | Home Assistant Core 官方源码克隆（含 core 子仓库） | 1030.9 MB | 26334 | 是（ha_core_official\core） | https://github.com/home-assistant/core.git（dev @ 2008551cc99 2026-06-22） |
| `simuprocject` | SimuHome 仿真内核源码（被控端本体） | 520.8 MB | 26315 | 是（simuprocject\Simuhome_experiment） | https://github.com/Mr-luo-q/Simuhome_experiment.git（main @ f8a813f 2026-06-17） |
| `tdp-nlu-private-main` | 外部项目副本：TDP-NLU 私有仓库 | 5934.3 MB | 214794 | 否 | (无版本信息) |
| `sandbox` | 外部项目副本：sandbox 实验目录 | 1469.0 MB | 224002 | 否 | (无版本信息) |
| `related paper` | 相关论文 PDF 与资料 | 317.9 MB | 134 | 否 | (无版本信息) |
| `milocoproject` | 外部项目副本：MILoco | 275.4 MB | 734 | 否 | (无版本信息) |
| `homebenchproject` | HomeBench 相关项目副本 | 56.3 MB | 22 | 否 | (无版本信息) |
| `sageproject` | SAGE 相关项目副本 | 15.7 MB | 130 | 否 | (无版本信息) |
| `qixuancai_papers` | 论文 PDF 收集（当前为空） | 0.0 MB | 0 | 否 | (无版本信息) |
| `agent_program/dsh` | 外部主线源码：DeepSeek Harness（DSH，插件化 agent harness，仅作研究参考，不入库） | 129.1 MB | 19405 | 是（agent_program\dsh） | https://github.com/deepseek-ai/deepseek-harness.git（master @ 22ddee3 2026-10-23） |
| `agent_program/codex` | 外部主线源码：OpenAI Codex CLI（本地 agent 客户端主仓，仅作研究参考，不入库） | 94.1 MB | 9776 | 是（agent_program\codex） | https://github.com/openai/codex.git（main @ 2cab11c 2026-10-27） |
| `s5hesproject/S5-HES-Agent` | 外部论文源码：S5-HES Agent（Society 5.0 智能家居仿真 agent 框架，arXiv 2603.01554，仅作参考，不入库） | 45.3 MB | 273 | 是（s5hesproject\S5-HES-Agent） | https://github.com/AsiriweLab/S5-HES-Agent.git（main @ fb7d87d 2026-03-05） |

## 3. 被忽略的大文件（登记）

| 文件 | 大小 |
| --- | --- |
| `_tools/mqtt/mosquitto-2.0.20-install-windows-x64.exe` | 27.0 MB |
| `finally new paper/论文/0524_4个bench/03_2026_arXiv_SMH-Bench-Environment-Grounded_智能家居环境推理基准_英.no_watermark.zh-CN.mono.pdf` | 26.4 MB |
| `related paper/91_2026_arXiv_SMH-Bench-Environment-Grounded_智能家居环境推理基准_英.no_watermark.zh-CN.mono.pdf` | 26.4 MB |
| `sandbox/reference paper/1_智能家居核心Benchmark/04a_SMH-Bench_本地整理版.pdf` | 26.4 MB |
| `finally new paper/论文/0524_4个bench/03_2026_arXiv_SMH-Bench-Environment-Grounded_EN.pdf` | 25.8 MB |
| `sandbox/reference paper/1_智能家居核心Benchmark/04_SMH-Bench_官方_arXiv_2606.01912.pdf` | 25.8 MB |
| `finally new paper/论文/0520_方法相关的论文/19_2026_arXiv_HomeFlow-Data-Flywheel-Smart-Home_数据飞轮智能家居训练_中.pdf` | 18.4 MB |
| `finally new paper/论文/0520_方法相关的论文/19_2026_arXiv_HomeFlow-Data-Flywheel-Smart-Home_EN.pdf` | 17.9 MB |
| `related paper/2024_2026_smart_home_search_collection/2026/2606.01230.pdf` | 17.9 MB |
| `related paper/new paper/SAGE_Sasha引用论文/02_SAGE相关/HomeFlow.pdf` | 17.9 MB |
| `related paper/new paper/SAGE_Sasha引用论文/01_Sasha相关/What-If-Smart-Homes-Could-See.pdf` | 15.7 MB |
| `related paper/new paper/SAGE_Sasha引用论文/01_Sasha相关/Vega.pdf` | 14.1 MB |
| `sandbox/reference paper/2_生成式沙盒与社会模拟/01_Generative_Agents_官方_arXiv_2304.03442.pdf` | 11.4 MB |
| `output/AAAI_2026_arXiv_20/16_2604.18037_HABIT_Chrono-Synergia_Robust_Progressive_Learning_Framework_for_Composed_Image_Retrieval.pdf` | 10.4 MB |
| `output/AAAI_2026_arXiv_20/17_2604.17898_ReTrack_Evidence-Driven_Dual-Stream_Directional_Anchor_Calibration_Network_for_Composed_Video_Retrieval.pdf` | 9.9 MB |
| `related paper/07_2025_arXiv_SimuHome-Temporal-Environment_智能家居代理基准_中.pdf` | 9.7 MB |
| `sandbox/reference paper/1_智能家居核心Benchmark/01a_SimuHome_本地中译整理版.pdf` | 9.7 MB |
| `finally new paper/论文/0524_4个bench/02_2026_arXiv_PersonalHomeBench-Personalized-Eval_个性化智能家居评估_英.no_watermark.zh-CN.mono.pdf` | 9.6 MB |
| `related paper/90_2026_arXiv_PersonalHomeBench-Personalized-Eval_个性化智能家居评估_英.no_watermark.zh-CN.mono.pdf` | 9.6 MB |
| `sandbox/reference paper/1_智能家居核心Benchmark/03a_PersonalHomeBench_本地整理版.pdf` | 9.6 MB |
| `output/AAAI_2026_arXiv_20/09_2605.27894_Towards_Unified_Vision-Language_Models_with_Incomplete_Multi-Modal_Inputs.pdf` | 9.5 MB |
| `related paper/new paper/133_2026_IEEE-IoTJ_SHACR-Conflict-Resolution-Smart-Home_多类别冲突解决_中.pdf` | 9.4 MB |
| `output/AAAI_2026_arXiv_20/15_2604.18051_INTENT_Invariance_and_Discrimination-aware_Noise_Mitigation_for_Robust_Composed_Image_Retrieval.pdf` | 8.8 MB |
| `sandbox/reference paper/1_智能家居核心Benchmark/03_PersonalHomeBench_官方_arXiv_2604.16813.pdf` | 8.8 MB |
| `related paper/2024_2026_smart_home_search_collection/2026/2606.22312.pdf` | 8.7 MB |
| `related paper/智能家居LLM与Agent精选14篇/2606.22312.pdf` | 8.7 MB |
| `sandbox/reference paper/4_任务型沙盒Benchmark补充/01_WebArena_官方_arXiv_2307.13854.pdf` | 8.7 MB |
| `output/AAAI_2026_arXiv_20/12_2604.25085_Optimally_Auditing_Adversarial_Agents.pdf` | 8.1 MB |
| `related paper/new paper/SAGE_Sasha引用论文/02_SAGE相关/SMH-Bench.pdf` | 7.5 MB |
| `output/AAAI_2026_arXiv_20/01_2610.39162_A_Novel_Approach_to_Evaluating_Evaluation_Metrics_for_Multi-Output_Structured_Prediction.pdf` | 7.4 MB |
| `finally new paper/论文/0520_方法相关的论文/11_2026_arXiv_Proactive-Rejection-Grounded-Execution-Intent-Analysis_双阶段意图分析范式_中.pdf` | 7.1 MB |
| `related paper/new paper/126_2026_arXiv_Proactive-Rejection-Grounded-Execution-Intent-Analysis_双阶段意图分析范式_中.pdf` | 7.1 MB |
| `finally new paper/论文/1111_其他相关的论文/05_LastAct_arXiv-2026_中文.pdf` | 7.1 MB |
| `finally new paper/论文/0520_方法相关的论文/17_2025_ACM-SenSys_TaskSense-Translation-Heterogeneous-Sensors_异构传感器任务翻译_英.no_watermark.zh-CN.mono.pdf` | 7.0 MB |
| `output/AAAI_2026_arXiv_20/20_2603.24023_Schema_on_the_Inside_A_Two-Phase_Fine-Tuning_Method_for_High-Efficiency_Text-to-SQL_at_Scale.pdf` | 6.7 MB |
| `related paper/2024_2026_smart_home_search_collection/2026/2603.16207.pdf` | 6.6 MB |
| `related paper/智能家居LLM与Agent精选14篇/2603.16207.pdf` | 6.6 MB |
| `finally new paper/论文/0520_方法相关的论文/05_2026-IMX-GenX Device Orchestration for Multimodal Generative Experiences面向多模态生成体验的设备编排.no_watermark.zh-CN.mono.pdf` | 6.6 MB |
| `finally new paper/论文/0520_方法相关的论文/18_2023_ACM-CHI_SAGE-Smart-Home-Agent-Grounded-Execution_SAGE智能家居代理落地执行_中.pdf` | 6.5 MB |
| `related paper/new paper/SAGE_Sasha引用论文/01_Sasha相关/TaskSense.pdf` | 6.5 MB |
| （其余 158 个小文件） | 276.7 MB |

## 4. 重新生成

```powershell
C:\ProgramData\anaconda3\python.exe _tools\update_source.py
```

## 5. 2026-12-07新增：轻量复现代码、数据与证据

本轮将以下独立实现纳入仓库，代码与冻结数据、结果JSON及中文说明共同保存。已有第1～3节的体积为历史快照；下表只登记本轮新增目录的用途及本地大文件边界。

| 目录 | 用途与入库范围 | 继续留本机的内容 |
|---|---|---|
| `homegenii_lite_demo` | HomeGenii原生HA验收、隔离运行时、旧50题及新100题、多模型开关思考评测 | .env与运行日志 |
| `adahome_lite_demo` | AdaHome编排、90题及72轮偏好、原始模型调用与计时 | .env、运行日志 |
| `micu_token_demo` | 特殊规格token的数据构建、训练脚本、128题六组结果、计时及8E5旧吞吐摘录 | 模型权重、mapping／qa／task_train训练检查点及日志 |
| `cider_lite_demo` | CIDER知识图谱、偏好与候选计划流程、本地4B三组结果 | .env、运行日志 |
| `harmony_lite_demo` | 5页Harmony的本地1.7B编排、记忆和24轮三组结果 | .env、PDF与运行日志 |
| `sageproject/deepseek_demo` | DeepSeek接口、存储适配、14题与CLIP探针证据 | 下载模型cache、日志；同级SAGE-main官方源码仍是外部依赖 |
| `ondevice_llm_lite_demo` | On-Device LLMs领域联合微调、去重数据、CPU四组生成与SVC对照、回复审阅及SVG附件；2026-12-09新增 | 原始公开下载data_raw、模型／适配器／合并与规范化基座、GGUF及运行日志 |

PDF继续按原规则只在本机保存；论文可检索文本和阅读说明入库。模型路径与哈希见各demo的冻结配置及完成证据；克隆仓库后需自行准备基座模型、依赖与凭据，MiCU检查点可按训练入口重建。没有将外部SAGE官方项目整体纳入Git。
