# 多步环境智能体的 MCTS 搜索树

核验时间：2026-10-27。本文把 MCTS 写成可实现规格，例子固定为多轮家庭任务。

## 1. 要解决的问题

线性 rollout：

```text
查询客厅状态 → 打开窗户 → 调节客厅空调 → 忘记关窗
最终失败
```

前 3 步已完成，第 4 步失败。若整条轨迹丢弃，前面有效动作也一起浪费。MCTS 把轨迹变成树：

```text
查询客厅状态
├─ 打开窗户
│  ├─ 调客厅空调
│  └─ 调卧室空调
└─ 查询设备
   ├─ 调客厅空调
   └─ 调卧室空调
```

每个节点复用已验证前缀，只重新探索尚未确定的分支。

### 1.1 MCTS 有收益的前提

假设第一步正确，第二步经常选错：

```text
查询客厅状态
  → 设置客厅空调 24°C         正确
  → 设置卧室空调 24°C         错误

MCTS 保留“查询客厅状态”这个共同前缀
只重新探索后面的设备选择
```

这是 prefix reuse，搜索预算集中在真正有分歧的节点。

假设小模型连一条可用动作都生成不出来：

```text
候选动作全部是：
  不存在的设备 ID
  不存在的工具名
  无法解析的 JSON

所有子节点 passable=0
所有终局 reward=0
```

这时 MCTS 不能从 1 个错误候选变出正确候选。增加 10 次或 100 次完整 rollout，只是在重复同一个零支撑的动作分布。

是否重复搜索可能有效，可以用简单概率判断。如果每次完整轨迹独立成功概率为 `p`，跑 `N` 次的命中概率是：

```text
P(hit) = 1 - (1 - p)^N
```

`p=0` 时，无论 `N=10` 还是 `N=100`，命中概率都是 0。只有模型候选分布中真实存在正确动作，重复采样才有概率命中。

MCTS 相比 Best-of-N 的附加价值是：

```text
Best-of-N
  从头重跑 N 条完整轨迹

MCTS
  复用正确前缀，把预算放到后续错误分支
```

因此：

```text
第一步对、第二步错
  → MCTS 很合适

每步都找不到有效动作
  → 先 SFT、动作约束、课程或枚举动作

每一步都可能生成合法动作，但没有 value
  → MCTS 仍难以判断哪条分支值得继续
```

节点粒度取决于环境契约。HomeFlow 这类执行型环境在完整工具调用并由环境返回 observation 后建立节点；部分 JSON、半次设备写入不能作为真实环境状态。若确实需要 token-level 或半个 action 的搜索，应把前缀补全交给 PrefixRL 一类方法，完成 schema 校验后再执行环境 step。

## 2. 节点与状态

```text
Node
├─ id
├─ parent
├─ children
├─ role                   User 或 Agent
├─ action                 从父节点执行的动作
├─ observation            环境返回值
├─ history                对话与工具历史
├─ state_snapshot          可恢复环境状态
├─ state_hash              物理状态去重键
├─ step_reward             当前步 progress/安全奖励
├─ terminal_success        是否满足 blueprint
├─ passable                是否还可能通往成功
├─ visits                  N(v)
└─ value_sum               W(v)
```

平均价值：

```text
Q(v) = W(v) / N(v)
```

用终局 verifier 时，Q(v) 是“走到该前缀后最终成功的比例”；加入 progress 后，它是未来累计 return。

去重键：

```text
key =
  blueprint_id
  + state_hash
  + canonical_history_hash
  + next_role
```

只按对话文本去重会把“窗户开着”和“窗户关闭”误认为同一节点。

## 3. HomeFlow MCTS-Flow 的具体结构

论文把节点定义为：

```text
v = <h_v, r_v>
```

`h_v` 是多轮历史和 HomeEnv 环境反馈，`r_v` 是下一轮由 User 还是 Agent 行动。

```text
User 节点
  → 生成 k_user 个受 blueprint 约束的用户回应
Agent 节点
  → 生成 k_agent 个候选动作
环境执行
  → 更新状态、observation、verifier progress
```

角色感知分支：

```text
k_agent > k_user
```

原因是 Agent 需要决定查状态、查设备、控设备、澄清和避免副作用；用户话术受 blueprint 限制，分支价值较低。

固定搜索预算下，HomeFlow 的消融为：

| `k_user` | `k_agent` | 数据生成成功率 |
| ---: | ---: | ---: |
| 1 | 1 | 80.4% |
| 3 | 1 | 82.6% |
| 1 | 3 | 84.7% |
| 3 | 3 | 85.3% |

Agent-only 扩到 3 可得到 84.7%，继续扩 User 只增加 0.6 个百分点。实现时应优先扩 Agent 动作。

## 4. 选择公式

HomeFlow 使用 UCB：

```text
score(u) =
    Q(u)
  + c_ucb * sqrt(2 * ln N(parent) / N(u))
```

其中：

```text
Q(u)
  该分支平均验证价值

N(u)
  被访问次数

第二项
  访问不足的分支探索奖励
```

节点还有 `passable` 标记：

```text
passable=1
  仍有未探索动作，或子树中存在成功路径

passable=0
  所有子分支都已确认失败，后续选择跳过
```

具体例子：

```text
查询客厅状态后
├─ 关闭窗户        访问 20 次，成功 16 次
├─ 打开窗户        访问 18 次，成功 2 次
├─ 查询空调规格    访问 1 次，尚未确定
└─ 调卧室空调      访问 25 次，成功 0 次，passable=0
```

搜索会以高概率继续 `关闭窗户`，同时偶尔访问 `查询空调规格`。不会再把预算耗在 `调卧室空调`。

## 5. 环境验证

HomeFlow 的终局值：

```text
R(terminal) =
  1 valid(history)
    * Π_k phi_k(final_state)
```

具体例子：

```text
phi_1  客厅温度 24~25°C
phi_2  客厅窗户关闭
phi_3  卧室温度变化 ≤0.5°C
phi_4  无非法动作
```

终局必须全部满足才得到 1。回传时更新所有祖先节点的 `visits` 和 `value_sum`。

若大多数轨迹全错，二值终局无法区分“调错房间”和“只差关窗”。实现应使用：

```text
search_value =
    terminal_success
  + α * progress
  - β * safety_violation
  - γ * invalid_actions
```

搜索主排序仍以最终成功率为先，progress 用于同分和全失败分支。

## 6. 搜索主循环

```python
def run_mcts(root, blueprint, budget):
    """在节点和环境步预算内执行 MCTS。"""
    while tree.used_budget < budget:
        node = select_by_ucb(root)
        children = expand(node, blueprint)
        for child in children:
            value = simulate_and_verify(child, blueprint)
            backpropagate(child, value)
    return root


def expand(node, blueprint):
    """按角色生成候选，并在可恢复状态上执行。"""
    width = k_agent if node.role == "agent" else k_user
    candidates = propose_actions(node, width, blueprint)
    return execute_legal_candidates(node.snapshot, candidates)


def backpropagate(node, value):
    """更新路径统计，并传播不可继续标记。"""
    while node is not None:
        node.visits += 1
        node.value_sum += value
        node.passable = node.terminal_success or any(
            child.passable for child in node.children
        )
        node = node.parent
```

真实实现必须加入异常处理、取消、异步 worker 和持久化节点日志。

## 7. 环境模块接口

| 模块 | 职责 | 输入 | 输出 | 不负责 |
| --- | --- | --- | --- | --- |
| `EnvironmentAdapter` | 执行动作、保存和恢复状态 | action、snapshot | observation、state、reward | 策略解码 |
| `BlueprintVerifier` | 检查目标、安全和 progress | state、blueprint | success、progress、violation | 生成候选动作 |
| `TreeSearch` | selection、expansion、backup | root、budget | 搜索树 | 训练策略 |
| `TrajectoryExtractor` | 从树提取完整轨迹 | success terminals | SFT/DPO/RL 样本 | 优化参数 |
| `DifficultyEstimator` | 用 subtree success 估任务难度 | tree statistics | 难度分数、过滤结果 | 改变任务定义 |

家庭环境至少需要：

```text
reset(blueprint_id, seed)
snapshot()
restore(snapshot)
step(action)
verify(blueprint, state)
state_hash(state)
```

缺少 snapshot/restore 时，必须支持从 root replay 到目标节点。

## 8. 搜索后提取什么

```text
成功 terminal 的所有 root-to-leaf 路径
  → SFT

同一前缀下的成功/失败兄弟分支
  → DPO chosen/rejected

失败轨迹的首个错误步骤
  → Agent-R 式 recovery 数据

节点的 subtree success rate
  → process value / step-Q 标签

完整 episode returns
  → GRPO / RLOO / DAPO / GSPO
```

只对完整 root-to-terminal 轨迹做 GRPO 最安全。不同前缀的内部节点期望回报不同，不能直接放进同一组。

## 9. 具体训练数据例子

失败轨迹：

```text
查询客厅状态 → 查询设备 → 设置卧室空调 → 报告完成
```

树中找到共享前缀：

```text
查询客厅状态 → 查询设备
├─ 设置卧室空调 → 失败
└─ 设置客厅空调 → 关闭窗户 → 成功
```

可得到：

```text
SFT
  设置客厅空调 → 关闭窗户

DPO
  chosen: 设置客厅空调 → 关闭窗户
  rejected: 设置卧室空调

Agent-R recovery
  在设置卧室空调处改为设置客厅空调

Step-Q
  Q(客厅设备, 设置客厅空调) > Q(客厅设备, 设置卧室空调)
```

## 10. 真机和端侧边界

MCTS 只能在高可恢复沙盒中执行分叉。真实 Home Assistant 的控制动作可能开关设备、改变温度或通知用户，不能在真机上反复试错。

```text
沙盒
  reset / snapshot / restore / step / verify
  允许 MCTS

真机
  只执行搜索后选中的最终轨迹
  执行前再做 schema 与权限校验
```

端侧 decode 慢时，树搜索应采用：

```text
只生成短结构化 action
不生成 Thinking
共享前缀 KV cache
Agent 节点 k=3，User 节点 k=1
限制 node_budget 和 max_depth
失败分支早停
环境 step 并行
```

一个合理起始预算：

```text
k_user=1
k_agent=3
max_depth=8~12
node_budget=100~300
max_invalid_actions=2
```

这些是起点。用户澄清本身是任务难点时，再提高 `k_user`。

## 11. 参考

```text
HomeFlow / MCTS-Flow       arXiv:2606.01230
LATS                       arXiv:2310.04406
Tree Search for LM Agents  arXiv:2407.01476
Agent Q                    arXiv:2408.07199
ReST-MCTS*                 arXiv:2406.03816
AlphaZero                  arXiv:1712.01815
MuZero                     arXiv:1911.08265
```
