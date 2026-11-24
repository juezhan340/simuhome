# 零方差组与 RLOO

核验时间：2026-10-27。本文回答两个问题：全对或全错时怎样重新制造训练信号，以及 RLOO 相比 GRPO 的收益和边界。

## 1. 零方差组的根因

同一 root task 的 K 条 episode 得到：

```text
[r1, r2, ..., rK]
```

如果所有 reward 相同：

```text
GRPO
  A_i = (r_i - mean(all rewards)) / std(all rewards) = 0

RLOO
  A_i = r_i - mean(rewards excluding i) = 0
```

此时 SAPO、GSPO、DAPO token normalization 都无法制造有效信号。需要改的是 reward 信息、任务难度或采样分布。

## 2. 先分清三类失败

```text
全对
  当前任务太简单
  或 reward 只测了一个已经满足的维度
  或不同轨迹的副作用、成本没有被记录

全错
  当前任务太难
  模型没有成功行为先验
  reward 只有终局 0/1
  或单点格式错误导致整条轨迹归零

全同但不是极端高低
  奖励分辨率为 0
  例如所有回答都得到 0.5 的模糊评审分
```

不同类别需要不同修法：

```text
全对 → 加难度、加约束、加质量维度、过滤
全错 → SFT、MCTS、课程、progress reward
模糊同分 → 改 verifier 或拆条件，不改 RL loss
```

## 3. 可行办法

### 3.1 DAPO dynamic sampling

DAPO 在训练前过滤全同组：

```text
生成批次
  → 按任务组检查 reward 是否全同
  → 丢弃 zero-variance groups
  → 继续生成
  → 达到 mixed-group 数量或最大生成批次数
```

verl 中的配置入口是 `algorithm.filter_groups`。适合 rollout 尚可负担、任务池里确实存在 mixed 组的场景。端侧 decode 慢时，必须设置 `max_num_gen_batches`，否则重采样成本会失控。

具体例子：

```text
第一次生成
  任务 A [0,0,0,0]
  任务 B [0,1,0,0]
  任务 C [1,1,1,1]

过滤后
  只训练任务 B

若过滤后 batch 不够
  继续采样任务 D、E...
```

### 3.2 自适应难度

RLVE 用可验证环境程序化生成任务，并根据当前策略调整难度：

```text
策略成功率太高
  → 增加设备、约束、步数和干扰

策略成功率太低
  → 减少组合复杂度
  → 先训练子目标
```

家庭环境可以调整：

```text
房间数 1 → 3
设备数 1 → 8
单条件目标 → 多条件目标
单轮控制 → 多轮澄清
普通设备 → 易冲突设备
无安全约束 → 婴儿/老人/能耗约束
```

参考 `RLVE`，arXiv:2511.07317。

### 3.3 Progress reward

全错仍可能有不同进度：

```text
任务
  客厅 24°C，窗户关闭，卧室温度不变

轨迹 A
  关闭窗户，设置客厅空调
  progress = 0.8

轨迹 B
  改卧室空调
  progress = 0.1

轨迹 C
  只回复“已完成”
  progress = 0
```

终局奖励可能全是 0，但 advantage 不再全为 0。

推荐奖励：

```text
r_t =
    λ_prog  * 目标完成率增量
  + λ_succ  * 最终成功
  - λ_safe  * 安全违规
  - λ_valid * 非法动作
```

连续距离项应使用 potential-based shaping：

```text
F(s, s') = γΦ(s') - Φ(s)
```

否则模型可能反复执行“短暂接近目标但没有完成任务”的动作。

### 3.4 SFT 冷启动与 MCTS

如果成功率为 0，在线 RL 没有可学的正样本。此时：

```text
小模型策略 + MCTS
  → 环境执行候选动作
  → verifier 检查 blueprint
  → 找到一条或多条成功路径
  → 成功路径做 SFT
  → 再进入 online RL
```

如果 MCTS 也因终局全 0 无法排序，需要子树成功率、process reward 或 step-Q。

### 3.5 Resample-on-Correct

rStar2-Agent 的 GRPO-RoC 直接把“保证正负混合”写进采样器：

```text
拒绝所有 reward 相同的组
至少保留若干成功轨迹
至少保留若干失败轨迹
对成功轨迹再按工具错误率、格式等重采样
```

具体例子：

```text
[0,0,0,0] → 拒绝
[1,1,1,1] → 拒绝
[0,0,1,1] → 保留
```

它适合已有少量成功的阶段，不能替代全错时的 SFT/MCTS。

### 3.6 多奖励解耦

如果任务本身全对，但轨迹质量不同：

```text
成功轨迹 A
  3 步，0 次无效调用

成功轨迹 B
  9 步，2 次调错设备
```

只测 success 会得到 `[1,1]`。加入：

```text
safety
invalid_calls
step_count
energy
side_effects
```

再用 GDPO 或加权 scalar reward，可以恢复差异。

### 3.7 扩大组大小与探索

组大小从 4 提到 8/16 会增加至少出现一次成功或失败的概率，但端侧成本线性增长。比盲目扩 K 更划算的做法是：

```text
同一 root task 固定 seed 与环境初态
按 K 条独立采样
保持合法温度与 top-p
对动作使用 schema constraints
并行环境 worker
prefix cache
```

## 4. 处理顺序

```text
第一步：统计
├─ all-correct group 比例
├─ all-wrong group 比例
├─ 每组来自哪个 blueprint
└─ 首个无效动作和最大 progress

第二步：改任务与 reward
├─ 全对：加难度、加约束
├─ 全错：SFT、MCTS、progress
└─ 全同：拆分 verifier

第三步：改采样
├─ DAPO group filtering
├─ GRPO-RoC 强制 mixed
└─ 自适应 difficulty

第四步：改优化器
└─ 只在前三层仍有差异后比较 GRPO/RLOO/GSPO
```

## 5. RLOO 的定位

RLOO 是独立的 critic-free policy-gradient 方法，不属于 GRPO 变体。它和 GRPO 共用“同一 prompt 多条 rollout”的采样格局。

```text
GRPO
  b = mean(r1..rK)
  A_i = (r_i - b) / std(r)

RLOO
  b_i = mean(r_j, j ≠ i)
  A_i = r_i - b_i
```

具体例子：

```text
rewards = [1, 0, 0, 1]

GRPO
  group_mean = 0.5
  std = 0.5
  A = [1, -1, -1, 1]

RLOO
  sample 1 的 baseline = (0+0+1)/3 = 0.33
  sample 1 的 advantage = 1 - 0.33 = 0.67
```

RLOO 的好处：

| 好处 | 实际意义 |
| --- | --- |
| 不需要 critic | 少一套 value model、优化器和显存 |
| leave-one-out baseline | 当前样本不进入自己的 baseline，减少自耦合 |
| 不除组内 std | 避免低方差任务被放大、高方差任务被压缩 |
| 连续 reward 可直接使用 | 不要求 0/1 正确性 |
| 实现和排查简单 | 异常时直接看 reward 与 LOO baseline |
| 适合短输出 | 不开 Thinking 的端侧动作成本较低 |

RLOO 的局限：

```text
全同 reward
  → 仍然零优势

长 CoT 长度偏置
  → 没有专门修正

不同任务 reward 尺度
  → 不除 std，梯度尺度可能差异较大

多步 credit
  → episode return 仍是粗粒度
```

## 6. 对当前环境的具体建议

```text
已有 5%~50% 成功率
  → DAPO filtered groups 与 RLOO/GRPO 对比

成功率低于 5%
  → 先做 MCTS/SFT/progress，暂不扩大 RL 组

成功率接近 100%
  → 提高任务难度或增加质量维度

多奖励
  → 先定义独立 verifier，再考虑 GDPO

异步严重
  → 记录 policy_version 与 staleness；必要时 VESPO
```

核心判断只有一条：

```text
奖励没有差异时先改信息源
奖励有差异后再选优化算法
```
