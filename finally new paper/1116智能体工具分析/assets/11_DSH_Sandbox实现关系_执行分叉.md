# DSH Sandbox 实现关系与执行分叉图说明

该图按四层泳道展示 Agent Scope 与 Sandbox 的关系。第一层是能力可见性：Agent Scope 提供当前在线 Agent 的局部工具、提示词和监听器，Tool Registry 沿 Scope 链生成模型可见工具集合。第二层是策略顺序：有副作用的工具先通过 Sandbox Policy Resolver 解析 Session 标准策略和本次调用覆盖；Permission Preset 作为长期输入写入 Session，Approval 只在模型请求严格更宽模式时介入，`allowed-once` 形成只覆盖当前调用的回灌。第三层从最终 Policy 明确分出两条箭头：进程执行先准备受限 runner 再 spawn，运行期间由系统内核对进程文件访问持续检查；文件系统变更先规范化并检查目标路径，再执行这一次文件操作。第四层把两类执行结果写回 Session。
