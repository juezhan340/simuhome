# 多步环境奖励与无 Thinking 的训练规格

核验时间：2026-10-27。本文把当前训练设定写成可实现规格：环境 verifier 给奖励，策略模型输出短动作，不生成 Thinking，训练按完整 episode 计算 return。

## 1. 术语与职责

```text
RLVE
  Reinforcement Learning with Adaptive Verifiable Environments
  由可验证环境程序化生成任务、执行动作、计算奖励并调整难度

RLVR
  Reinforcement Learning with Verifiable Rewards
  以规则或程序验证正确性的奖励设计

GRPO-family
  GRPO、RLOO、DAPO、GSPO 等策略优化方法
```

你这套系统的准确描述是：

```text
环境负责任务、状态转移和可验证奖励
策略模型负责多步动作
GRPO-family 负责从 episode return 更新策略
```

训练不需要额外 reward model，但需要环境 verifier、策略 rollout 和 advantage 计算。

## 2. 系统数据流

```text
Blueprint / task seed
        ↓
Environment.reset()
        ↓
┌──────────────────────────────────────┐
│ 当前 observation + history           │
│        ↓                             │
│ policy 生成短 action，不生成 Thinking │
│        ↓                             │
│ Environment.step(action)             │
│        ↓                             │
│ observation, state, reward, done     │
│        ↓                             │
│ verifier 记录 progress / safety      │
└──────────────────────────────────────┘
        ↓
episode return G_i
        ↓
同一 root task 的 G_1...G_K
        ↓
GRPO / RLOO / DAPO / GSPO
```

## 3. 数据契约

每次 rollout 至少保存：

```text
episode_id
root_task_id
blueprint_id
environment_seed
policy_version
step_index
observation_ids
action
action_token_ids
step_reward
done
action_mask
old_logprob
state_hash
```

策略损失只覆盖 `action_token_ids`。以下 token 必须 mask：

```text
system prompt
user utterance
environment observation
tool result
padding
```

完整 episode return：

```text
G_i = Σ_t γ^(t-1) r_i,t
```

家庭控制任务通常不超过几十步，可先设 `γ=1`；长期生活流任务再调整折扣。

## 4. 奖励规格

推荐把奖励分成可验证项：

```text
r_t =
    λ_prog  * progress_delta
  + λ_succ  * final_success
  - λ_safe  * safety_violation
  - λ_valid * invalid_action
  - λ_cost  * efficiency_penalty
```

各项必须由环境状态计算：

```text
progress_delta
  blueprint 条件完成率在本步的增量

final_success
  episode 终止时全部条件满足

safety_violation
  越权、危险设备操作、影响受保护房间

invalid_action
  不存在设备、非法参数、工具 schema 失败

efficiency_penalty
  重复调用、无进展步数、无必要设备动作
```

如果使用“离目标越近”的距离项，应采用 potential-based shaping：

```text
F(s, s') = γΦ(s') - Φ(s)
```

这样可以避免任意距离奖励改变原任务的最优策略。

## 5. 无 Thinking 的影响

不生成 Thinking 后：

```text
模型每次只输出工具调用、设备动作或澄清问题
单步 decode 明显缩短
环境反馈成为主要的中间状态来源
episode 总 token 仍可能很长
```

因此长度偏置的主要来源从“单条 CoT”变成“整条多轮历史 + 动作序列”。Dr. GRPO 和 LUSPO 仍有研究价值，优先级低于任务难度、group filtering 和多步 credit。

## 6. 优化器选择接口

### GRPO / RLOO

```text
输入
  同一 root task 的 K 条完整 episode
输出
  每条 episode 的标量 advantage

GRPO
  A_i = (G_i - mean(G)) / std(G)

RLOO
  A_i = G_i - mean(G excluding i)
```

### DAPO

```text
输入
  zero-variance group 比例、成功/失败任务分布
输出
  有训练价值 mixed groups

动作
  过滤 G 全相同的组
  重复采样直到凑够 batch
  对 token loss 使用全局 active-token normalizer
```

### GSPO

```text
输入
  整条 episode 的最终成功或累计 return
输出
  每轮动作 token 共用同一个 sequence ratio

动作
  用整条 episode likelihood ratio 做 trust region
```

### GDPO

```text
输入
  success、safety、format、efficiency 等多个独立 reward
输出
  每维组内归一化后加权聚合的 advantage
```

## 7. 推荐配置

```text
第一阶段
├─ GRPO：基本可运行性
├─ RLOO：少归一化偏置的 baseline
├─ DAPO：mixed group 与 token normalization
└─ GSPO：最终 episode reward

第二阶段
├─ GDPO：多奖励
├─ SAPO：GSPO 少量坏 token 损伤整条序列
└─ VESPO：异步 rollout 且 staleness 高

暂不默认启用
├─ LUSPO / VESPO：论文较新
├─ GMPO / DPPO：只在 ratio 或 clip 故障时
└─ Clip-Cov / KL-Cov：只在熵塌缩时
```

## 8. 失败处理

```text
全错多
  → SFT / MCTS / curriculum / progress reward
  环境返回：
    status="no_success"
    first_error_step
    max_progress

全对多
  → 提高任务难度或增加有效约束
  环境返回：
    status="saturated"
    path_cost
    safety_margin

rollout 过慢
  → 短 action、no Thinking、prefix cache、并行环境
  环境返回：
    status="timeout"
    elapsed_ms
    completed_steps
```

## 9. 模块边界

| 模块 | 职责 | 输入 | 输出 | 不负责 |
| --- | --- | --- | --- | --- |
| `EnvironmentAdapter` | 执行动作并保存状态快照 | action、seed | observation、reward、state | 策略更新 |
| `BlueprintVerifier` | 校验目标条件与安全 | state、blueprint | progress、success、violation | 生成动作 |
| `RolloutManager` | 组织同 root task 的多条 episode | policy、task seed、K | trajectory groups | 修改 reward 定义 |
| `AdvantageBuilder` | 按完整 episode 计算 advantage | group returns | token-aligned advantage | 任务生成 |
| `PolicyTrainer` | 计算 policy/DPO/GRPO loss | trajectories、advantage | policy update | 环境状态转移 |
| `DifficultyController` | 依据成功率调任务难度 | mixed-group 比例 | 新任务分布 | 代替 verifier |

建议落地路径（编码阶段再创建）：

```text
rl_env/
├─ environment_adapter.py
├─ blueprint_verifier.py
├─ rollout_manager.py
├─ advantage.py
└─ trainer_bridge.py
```

## 10. 最小验收

```text
1. 每条 episode 能重建完整 action mask
2. 同 root_task_id 的组能稳定复现
3. 全对、全错、mixed 三类组都有计数
4. verifier 的 progress 与 final success 可分开读取
5. 关闭 Thinking 后仍能定位首个无效动作
6. 更换 policy loss 时，只改变 loss，不改变 rollout 数据
```

满足这些条件后，GRPO/RLOO/DAPO/GSPO 的对比才有意义。
