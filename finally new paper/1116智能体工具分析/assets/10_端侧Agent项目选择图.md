# 端侧 Agent 项目选择图说明

最后修改：2026-11-19 21:15（Asia/Shanghai）

这张图按学习目标选择主线。最小循环从 smolagents 开始，真实手机 Harness 优先读 Android Agent Runtime，同时用 PhoneClaw 理解小模型约束。手机 GUI 操作则由 MobileAgent、mobilerun 和 OpenGUI 分别补研究谱系、工程分层与产品执行链。

Jetson 与机器人方向以 edge-agents 为端侧工作流入口，再用 ROSA、RAI 和 tiny_agent 补 ROS 工具、Physical AI 架构和微内核实现。本地语音与家庭设备方向使用 OVOS 和 Home Assistant 学习消息流、设备实体和长期运行，不能把这两个项目直接当作完整 LLM Agent Loop。
