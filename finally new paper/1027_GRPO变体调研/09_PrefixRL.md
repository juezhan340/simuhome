# PrefixRL：从已有成功前缀继续做 On-Policy RL

核验时间：2026-10-27。本文讲的是 LLM 强化学习论文 *Reuse your FLOPs: Scaling RL on Hard Problems by Conditioning on Very Off-Policy Prefixes*（arXiv:2601.18795）中的 PrefixRL。

另有一个 2022 年 NVIDIA 的 PrefixRL，用于设计并行前缀加法器电路，和本文的 LLM 方法同名但目标不同。

## 1. 一句话定义

```text
PrefixRL
  把旧策略或别的模型已经生成的成功轨迹切开
  → 只保留前半段前缀作为题目条件
  → 当前策略从该前缀继续生成后半段
  → 用环境或答案 verifier 对完整轨迹给奖励
  → 正常做 on-policy RL
```

它没有让模型模仿旧轨迹，只把旧轨迹当作“从哪里开始”的提示。

## 2. 和 SFT、OPD 的区别

```text
普通 SFT
  固定旧轨迹 y
  学生逐 token 模仿全部 y

OPD
  学生自己生成 y
  教师在学生的 token 上给概率分布或 KL

PrefixRL
  旧成功轨迹只拿出前缀 y_<h
  学生从 y_<h 后自行生成 y_>=h
  只根据最终 reward 优化学生自己生成的部分
```

具体对比：

```text
已有成功轨迹
  查询客厅状态 → 关闭窗户 → 设置客厅空调 24°C

SFT
  学生模仿四个动作

OPD
  学生从题目开始自己走
  教师给每一步 token 监督

PrefixRL
  题目后面附加：
    查询客厅状态 → 关闭窗户
  学生自己生成：
    设置哪个房间的空调、温度多少、如何验证
  verifier 判断最终家庭状态
```

OPD 需要教师 logits/log-prob；PrefixRL 只需要文本前缀。前缀也可以来自不同模型家族。

### 2.1 关键边界：半步文本与环境 step

MCTS 没有一条数学定理规定“节点只能放在完整步骤之后”。节点可以放在 token chunk、一个 thought、一个完整工具调用或一次环境转移之后，取决于状态和 value 如何定义。

但在 HomeFlow 这类**执行型环境 MCTS**中，树的节点是已经执行并得到环境反馈的交互前缀：

```text
完整工具调用
→ 环境执行
→ 新 observation / state
→ 新节点
```

环境不能执行半个 JSON，也不能只执行一次设备写入中的半段。此时的原子边界是：

```text
一个完整工具调用
或一次环境 step
```

PrefixRL 的前缀则可以直接落在 token 上：

```text
{"tool":"set_temperature","args":{
  "device_id":"living_room_ac",
  "value":
```

PrefixRL 可以让当前策略从这个未完成 JSON 继续生成：

```text
24
}}
```

生成完成后，环境再执行整个工具调用。被截断的是**文本动作**，不是环境事务。

| 粒度 | PrefixRL | 环境型 MCTS | 推理型 MCTS |
| --- | --- | --- | --- |
| token / 半句 | 可以直接截断 token 前缀 | 只能作为未执行文本节点 | 可做 token/thought 搜索 |
| 完整工具调用 | 可截在调用前或调用后 | 可在执行后建节点 | 取决于动作定义 |
| 环境 step | 不绕过环境原子性 | 基本分支单位 | 有环境时可使用 |
| 状态转移后 | 可接 OPD/RL | 标准节点边界 | 标准节点边界 |

因此准确表述是：

```text
PrefixRL 可以切半段生成文本
MCTS 也可以设计 token-level 节点
执行型环境 MCTS 通常只能切在完整可执行动作之后
```

如果希望环境 MCTS 也利用 PrefixRL 式半步，可以采用：

```text
环境 MCTS 选出一个文本前缀节点
→ PrefixRL 在当前策略上补全
→ schema 校验
→ 环境执行完整动作
```

这属于 MCTS 与 PrefixRL 的混合，不是在一个真实设备调用执行到一半时暂停。

## 3. 为什么要这样做

困难任务上的普通 RL：

```text
从空题目开始 rollout
→ 很少有完整成功轨迹
→ reward 全 0
→ group advantage 为 0
→ 训练停滞
```

从成功前缀开始：

```text
题目 + 正确前缀
→ 当前策略已经处在较高回报状态
→ 更容易采到非零奖励
→ 从后半段学习如何完成任务
```

论文称这是把以前花掉的 inference / RL FLOPs 重新利用。

## 4. Prefix 长度控制难度

```text
无前缀
  h=0
  最难，当前策略要从第一步完整探索

短前缀
  只提示前 1~2 步
  仍有较多探索空间

长前缀
  已提示大部分解题路径
  当前策略只需完成最后几步
  很容易得到正奖励
```

训练时通常同时放多档前缀：

```text
D_RL =
  D_no_prefix
  + D_prefix_25%
  + D_prefix_50%
  + D_prefix_75%
```

只训练长前缀时，模型可能学会依赖提示；混入短前缀和无前缀题，才能把能力迁移回原始题目。

论文提出一个经验现象：

```text
back-generalization
  只在带前缀问题上训练
  原始无前缀问题的性能也能提高
```

原因是模型不只记住“前缀后该接什么”，还会从非零奖励中逐渐识别哪些策略更容易成功。

## 5. 完整训练流程

```text
1. 在困难题上用旧模型、基础模型或别的模型做 rejection sampling

2. 只保留最终答案或环境状态正确的轨迹

3. 对每条成功轨迹按 token 比例截取多个前缀

4. 构造 prefixed problems：
     原始问题 + 成功前缀

5. 当前策略从 prefixed problem 之后继续采样 suffix

6. verifier 对最终完整结果打分

7. 用 PPO / GRPO 等 on-policy RL 更新

8. 同时保留原始无前缀问题，防止依赖提示
```

形式化目标：

```text
max_π
  Σ_{x_pre ∈ D_pre} E_{y~π(·|x_pre)} r(x_pre, y)
  +
  Σ_{x ∈ D} E_{y~π(·|x)} r(x, y)
```

前缀只改变 sampling distribution，不把旧轨迹的 token 当作监督标签。

## 6. 具体例子

困难任务：

```text
用户：“客厅有点闷，调舒服一点”

环境初态
  客厅 29.5°C
  窗户打开
  卧室有婴儿

正确完整轨迹
  1 查询客厅状态
  2 关闭客厅窗户
  3 设置客厅空调 24°C
  4 检查卧室温度
```

PrefixRL 可以构造：

```text
难度 A：无前缀
  完整四步都由当前策略生成

难度 B：提示第一步
  prompt 已含“查询客厅状态”
  当前策略生成 2~4 步

难度 C：提示前两步
  prompt 已含“查询客厅状态 → 关闭窗户”
  当前策略生成设备、参数和验证

难度 D：提示前三步
  prompt 已含前三个动作
  当前策略只需验证和结束
```

每个难度都根据最终环境状态给 reward，不要求模型逐字复现旧轨迹。

## 7. 为什么同时保留无前缀题

如果不保留无前缀题：

```text
模型每次都已看到前两步
→ 可能永远学不会主动选择第一步
→ 部署时没有 hint
→ 分布不匹配
```

保留无前缀题：

```text
有前缀题
  提供高回报状态和非零学习信号

无前缀题
  要求模型自己到达这些高回报状态

两者联合
  用前缀 bootstrap，用无前缀保持可部署性
```

论文也发现 prefix length 分布很重要。非常长的前缀只适合先解锁奖励，最终仍要逐渐增加无前缀和短前缀比例。

## 8. PrefixRL 与 OPD 的关系

```text
PrefixRL
  使用教师/旧策略的成功文本前缀
  不需要教师 logits
  继续部分由学生 on-policy 生成
  靠环境 reward 优化

OPD
  使用教师 token-level 分布
  需要 logits 或 log-prob
  在学生的完整轨迹上给 dense supervision
```

两者可以组合：

```text
教师或 MCTS 找到成功轨迹
→ 截取困难状态前缀
→ PrefixRL 让学生完成
→ 教师再在学生 suffix 上做 OPD
→ 最终学生 RL
```

这样：

```text
PrefixRL
  解决“从空题目开始全错”

OPD
  解决“有轨迹但 token credit 稀疏”

RL
  解决“教师分布不一定等于最终任务最优”
```

## 9. 适合什么任务

适合：

```text
困难数学题
长 CoT 推理
代码生成
多步工具调用
长程环境 agent
已有旧推理日志但当前策略采不到成功
教师无法提供 logits，只能提供正确文本
```

不容易发挥作用：

```text
完全没有任何正确轨迹
前缀本身包含错误
前缀来自不可执行或不可验证数据
所有前缀都过长，模型只学会依赖提示
最终任务无法用 verifier 判断
```

## 10. 与 MCTS 的关系

MCTS 会产生树和多个共享前缀。PrefixRL 可以直接消费这些前缀：

```text
MCTS
  在根节点附近发现困难
  → 找到若干高价值中间节点

PrefixRL
  从这些节点继续做 on-policy RL
  → 不必在训练时保留整棵树
```

MCTS 不是 PrefixRL 的必要条件。一条成功的旧轨迹也可以切出前缀；区别在于 MCTS 能提供多条不同前缀和节点统计。

## 11. 论文证据

论文设置：

```text
RL policy
  distilled Llama-3.1-8B-instruct

off-policy trace 来源
  基础模型 rejection sampling
  也测试 Qwen3-4B-instruct 生成的 prefixes
```

结果：

```text
相比“SFT 旧轨迹再 RL”
  PrefixRL 达到相同 reward 约快 2 倍
  最终 reward 提高超过 45%

计算量包含最初 rejection sampling
  advantage 仍存在

AIME'25 pass@1
  compute-matched 下提高 12%

跨模型 prefix
  仍然有效
```

论文还证明：当 prefixes 来自正确且可实现的轨迹时，PrefixRL 目标与标准 RL 最优解一致，并降低达到近优策略所需样本量。

## 12. 局限

```text
依赖成功 trace
  若教师或旧策略完全找不到成功轨迹，仍无前缀可用

前缀质量
  错误前缀会把模型引导到错误状态

过于简单
  长前缀会让 reward 密集，但模型可能只学会“补最后一步”

分布依赖
  缺少无前缀/短前缀训练时，部署题目会重新全错

理论前提
  最优性一致依赖正确、可实现的前缀轨迹

成熟度
  2026-01 论文，当前没有找到稳定官方训练框架集成和公开主仓
```

## 13. 对你的训练路线意味着什么

如果 1.5B/1.7B 学生从零完整轨迹经常全错，但 7B/8B 教师偶尔能生成正确轨迹，可以先做：

```text
教师 rejection sampling
→ 保留成功轨迹
→ 截取 25%、50%、75% 前缀
→ 小模型从这些前缀完成
→ verifier 给完整轨迹 reward
→ PrefixRL + 无前缀混合训练
```

它的用途比普通 SFT 更接近你想要的“冷启动”：

```text
不是逼模型模仿教师整条轨迹
而是把模型放到更高回报状态，再让它自己探索完成方式
```

最终仍需：

```text
逐步减少前缀提示
→ 回到完整无前缀 RL
→ 学生才具备独立 rollout 能力
```

## 14. 参考

```text
Reuse your FLOPs: Scaling RL on Hard Problems by Conditioning on
Very Off-Policy Prefixes
arXiv:2601.18795

2022 NVIDIA PrefixRL
PrefixRL: Optimization of Parallel Prefix Circuits using Deep RL
arXiv:2205.07000
```
