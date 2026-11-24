# verl 与 TRL 的 GRPO 支持与成熟度

核验时间：2026-10-27。本文只统计模型实际可配置、可执行的算法原语，不把示例脚本、异步训练框架和等价向量化实现重复算成新算法。

```text
verl
  正式版 v0.9.1
  14 个 AdvantageEstimator
  12 个 policy-loss 注册项
  5 种 loss aggregation

TRL
  正式版 v1.16.0
  8 个显式 loss_type
  另有 GSPO、GDPO 两个配置组合
  独立提供 RLOOTrainer
```

## 1. 先看口径

GRPO 训练可以拆成四层：

```text
 AdvantageEstimator
   如何从同组 rollout 计算 advantage
          ↓
 Policy loss
   token ratio、sequence ratio、clip 或平滑 gate
          ↓
 Loss aggregation
   token、sequence、local batch 或 global constant
          ↓
 Sampling / rollout control
   zero-variance filtering、truncation、async correction
```

因此“支持多少种 GRPO”没有单一数字。verl 的 14 × 12 是原语组合空间，不能当成 168 个成熟算法；TRL 的 8 个 `loss_type` 也不包含 GSPO、GDPO 和 RLOO。

## 2. TRL 的实际支持范围

TRL 的八个 `loss_type` 是：

```text
grpo
dr_grpo
dapo
bnpo
cispo
sapo
luspo
vespo
```

| 配置 | 实际机制 | 主要用途 |
| --- | --- | --- |
| `grpo` | 按 response 长度归一化 | 原始 GRPO 基线 |
| `dr_grpo` | 固定常数归一化，配合 `scale_rewards=none` | 去除长度与组内 std 偏置 |
| `dapo` | 全局 active-token 归一化 | 长输出去长度偏置；TRL 当前默认 |
| `bnpo` | 按 local batch active token 归一化 | 归一化消融，结果受 batch 切分影响 |
| `cispo` | clip importance weight，并对其 stop-gradient | 长上下文、工具环境的高效训练 |
| `sapo` | 用平滑 gate 替代硬 clip | 减少少量 off-policy token 对整条序列的损伤 |
| `luspo` | 长度无偏的 sequence policy objective | GSPO 出现长度塌缩时使用 |
| `vespo` | 非对称平滑 sequence weight | 严重异步、rollout 陈旧时使用 |

另外两项不是单独的 `loss_type`：

```text
GSPO
  loss_type="grpo"
  importance_sampling_level="sequence"
  epsilon≈3e-4
  epsilon_high≈4e-4

GDPO
  multi_objective_aggregation="normalize_then_sum"
  每个 reward 维度独立组内归一化，再聚合
```

所以 TRL 可还原 10 个具名 GRPO-family 配置：八个 loss type，加 GSPO 和 GDPO。

RLOO 独立于这十个配置：

```text
TRL 提供单独的 RLOOTrainer
算法来源是 REINFORCE-style leave-one-out baseline
verl 只是把它作为同一个 actor 框架中的 adv_estimator
```

`AsyncGRPOTrainer` 属于异步 rollout 和权重同步基础设施，不算新的 policy objective。

## 3. verl 的实际支持范围

`AdvantageEstimator` 共 14 项：

```text
gae
grpo
reinforce_plus_plus
reinforce_plus_plus_baseline
remax
rloo
opo
grpo_passk
gpg
rloo_vectorized
grpo_vectorized
optimal_token_baseline
tir_optimal_token_baseline
gdpo
```

其中 `grpo_vectorized`、`rloo_vectorized` 是计算实现，不是新目标。Dr. GRPO 也不是独立 estimator，而是：

```text
adv_estimator=grpo
norm_adv_by_std_in_grpo=False
loss_agg_mode=seq-mean-token-sum-norm
```

policy-loss 注册项共 12 个：

```text
vanilla      dppo_tv      dppo_kl     gspo
sapo         gpg          clip_cov    kl_cov
geo_mean     dro          cispo       bypass_mode
```

`bypass_mode` 是 REINFORCE/PPO-clip 的分派入口，不是独立 loss。其余 11 项中，真正有 canonical recipe 和较高使用度的是 `vanilla`、`gspo`、`sapo`、`gpg`、`cispo`、`geo_mean`、`dppo_*`。

5 种 aggregation：

```text
token-mean
token-sum
seq-mean-token-sum
seq-mean-token-mean
seq-mean-token-sum-norm
```

名称相同不代表公式相同。以最常用的三条为例：

```text
原始 GRPO
  seq-mean-token-mean

DAPO loss
  token-mean

Dr. GRPO
  seq-mean-token-sum-norm + 固定 normalizer + 关闭 std scaling
```

## 4. 成熟度分级

这里的“成熟”按官方默认、canonical recipe、论文清晰度和公开复现面综合判断，不代表在所有任务上效果最好。

| 级别 | 方法 | 判断 |
| --- | --- | --- |
| 一线 | GRPO、Dr. GRPO、DAPO、GSPO、RLOO | 公式清楚，两个框架或至少一个主流框架有稳定支持，适合主实验与 baseline |
| 条件试验 | CISPO、SAPO、GDPO、GPG、GMPO、DPPO | 有明确故障场景和公开实现，但适用边界更窄或论文更新 |
| 研究型 | LUSPO、VESPO、OPO、OTB、TIR-OTB、GRPO-PassK、Clip-Cov、KL-Cov、DRO | 适合单变量消融或特定问题，不宜默认替换主方案 |

具体判断：

```text
DAPO
  TRL 当前默认 loss；verl 提供完整 token-level loss、clip-higher、
  group filtering 和 overlong shaping recipe

Dr. GRPO
  改动小，便于做单变量去偏对照

GSPO
  两个框架都有 sequence-level 实现；大 MoE 和序列奖励场景证据较强

RLOO
  不做 std 归一化，leave-one-out baseline 简单；
  与全同奖励组的零方差问题无关

CISPO / SAPO / GDPO
  已有公开实现，分别面向 IS 权重、平滑 trust region、多奖励解耦

VESPO
  只在严重 off-policy 和 staleness 下体现优势
```

## 5. 两个框架的边界

```text
TRL
├─ 单卡和 LoRA 上手快
├─ loss_type 齐全，但 DAPO dynamic sampling 不在 GRPOConfig 内
└─ zero-std group 只记指标，不会自动重采样

verl
├─ advantage、policy loss、aggregation、rollout correction 解耦
├─ 支持 group filtering、异步 rollout 和大规模训练
└─ 配置空间更大，实验设计必须固定其它变量
```

TRL v1.12 也已经包含上述八个 `loss_type`。为了名称升级到 1.16 没有必要；升级理由应是接口、修复或其它训练能力。

## 6. 源码依据

```text
TRL v1.16.0
trl/trainer/grpo_config.py
trl/trainer/grpo_trainer.py
trl/trainer/rloo_trainer.py
docs/source/grpo_trainer.md

verl v0.9.1
verl/trainer/ppo/core_algos.py
verl/trainer/config/ppo_trainer.yaml
verl/trainer/config/actor/actor.yaml
docs/algo/grpo.md
docs/algo/dapo.md
docs/algo/opo.md
examples/{grpo,gspo,sapo,gmpo,dppo,gdpo,cispo,gpg}_trainer/
```

上述文件中的枚举与注册项已在正式 tag 和当前 main 上交叉核对，版本之间本次统计结果一致。
