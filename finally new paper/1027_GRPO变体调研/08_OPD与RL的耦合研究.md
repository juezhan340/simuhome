# OPD 与 RL 的耦合研究

核验时间：2026-10-27。OPD 指 On-Policy Distillation：学生在自己的 rollout 上接受教师反馈。本文区分“OPD 辅助 RL”和“RL 改善 OPD”两条方向，并筛选对小模型有直接证据的方法。

## 0. 直接回答：1.5B/1.7B 学生与 7B/8B 教师怎么排

目标是训练一个能在目标环境中稳定工作的 1.5B~1.7B 学生，大模型只是中间教师。核心结论：

```text
单纯 OPD 会近似复制教师能力
OPD → 学生 RL 可以继续超过教师
教师 RL 的检查点不能只看“独立解题准确率”
还要看“从学生错误前缀继续纠正”的能力
```

### 0.1 最接近你提出的路线

```text
7B/8B 教师
├─ 少量 schema/任务 SFT
├─ 环境 verifier RL
└─ 在 student-induced prefixes 上补 RL
          ↓
1.5B/1.7B 学生
├─ 少量 tool/schema SFT
├─ 在自己的 rollout 上接受 OPD
├─ GRPO/DAPO 与环境交互
├─ OPD 作为 dense auxiliary loss
└─ 学生接近教师后撤掉 OPD
```

这条路线成立，但教师训练有一个比“先 SFT 再 RL”更关键的步骤：

```text
普通教师
  从干净题目开始解题很强

学生遇到的教师
  需要从“查询客厅状态 → 错误选择卧室空调”这种状态继续纠正
```

如果教师只在自己的正确轨迹上学过，它面对学生错误 prefix 时可能不稳定。Prep-OPD 的做法是用学生真实 prefix 先 RL 教师：

```text
学生采样 prefix
→ 教师从该 prefix 继续
→ 环境判断最终是否成功
→ 用结果训练教师
```

因此更推荐：

```text
教师 SFT
→ 普通任务 RL
→ 学生 prefix 上的教师 RL
→ 冻结或缓慢更新教师
→ 学生 OPD + RL
```

### 0.2 教师是否必须做 RL

```text
教师本身已会工具格式，且成功率高
  → 可以少做 SFT，直接 verifier RL

教师不会目标环境 schema 或工具语义
  → 先做 schema SFT

教师独立成功，但从学生错误状态继续时效果差
  → 必须做 student-induced prefix RL

教师只比学生高几个点
  → OPD 收益有限，先增强教师或换自蒸馏

教师无 logits，只能给文本
  → 标准 token-level OPD 不可用，只能做筛选、偏好或反馈蒸馏
```

#### 教师能力的实际门槛

教师不需要先训到最高 benchmark，但“只要更大就足够”也不成立。三种用途的门槛不同：

| 用途 | 需要的教师能力 | 不需要的能力 |
| --- | --- | --- |
| 生成成功轨迹 | 在部分任务上能成功，并产生多种可执行路径 | 全任务、高平均准确率 |
| OPD token teacher | 在学生真实 prefix 上仍能给出可靠分布和纠错 | 只在自己干净轨迹上表现好 |
| 候选排序/评判 | 能稳定判断成功、失败和约束违反 | 必须自己生成完整答案 |

用“用教师造冷启动数据”时，可以只保留教师成功且通过 verifier 的轨迹。教师平均成功率不高，只要存在足够多的成功轨迹，仍有价值：

```text
teacher_success_rate
  → 决定需要生成多少候选

teacher_success_diversity
  → 决定能覆盖多少不同路径

valid_action_rate
  → 决定哪些轨迹能进入 SFT
```

用于 token-level OPD 时，需要额外看：

```text
teacher_success_from_student_prefix
  → 学生已经走到错误状态后，教师还能否纠错

teacher_token_reliability
  → 工具名、房间 ID、参数 token 是否稳定

teacher_student_distribution_gap
  → 教师是否强迫学生进入不适合其容量的分布
```

具体例子：

```text
学生状态
  查询客厅状态 → 错误选择卧室空调

教师 A
  独立解题 90%，但接到该 prefix 后继续失败
  → 不适合做这个节点的 OPD 教师

教师 B
  独立解题 70%，但能从错误 prefix 改调客厅空调
  → 更适合做 OPD 教师
```

因此教师选择应关注覆盖面：

```text
足够多成功任务
多种成功路径
学生错误状态上的纠错能力
可用的 log-prob / logits
与学生兼容的 tokenizer、chat template、动作 schema
```

教师规模是重要先验，但领域适配、teacher-student 分布距离、工具 schema 和 logprob 可访问性同样决定成败。

### 0.3 学生是否会永远被教师封顶

纯 OPD 的近似上界通常是：

```text
在相同部署分布上
student ≈ teacher
```

原因是 OPD 目标是拟合教师条件分布。学生能否超过教师取决于以下几点：

```text
学生只在窄目标域部署，教师能力分散在更广任务
学生通过环境 RL 直接优化最终 reward
教师带 privileged 信息，但学生部署时不需要该信息
教师专门在学生的错误状态上训练
学生参数容量适合目标动作空间
```

RetireOPD 的实验明确报告：联合 RL+OPD 的学生在每个设置下都超过自己的 skill-conditioned teacher。因此准确表述是：

```text
纯模仿式 OPD 有教师封顶风险
OPD 作为初始化或辅助 loss，再接 RL，可以超过教师
```

### 0.4 几种可实施的路线

| 路线 | 教师训练 | 学生训练 | 优点 | 风险 |
| --- | --- | --- | --- | --- |
| A. 你提出的顺序 | SFT → RL | SFT → OPD → RL | 逻辑直观，教师先提供高质量分布 | 如果教师没练过学生状态，OPD 在错误 prefix 上不可靠 |
| B. 推荐主路线 | SFT → RL → student-prefix RL | SFT → OPD → RL | 教师能纠正学生实际错误 | 实现和算力高于 A |
| C. 联合 OPD+RL | 固定或缓慢更新 | SFT → `L_RL + λL_OPD` | OPD 补 token credit，RL 决定任务方向 | λ、KL 方向与教师可靠性需要调 |
| D. 互相训练 | 大模型也学 | 小模型也学 | CoDistill-GRPO 可共享小模型 rollout | 系统复杂，两个策略同步更新 |
| E. 自蒸馏 | 无独立教师 | 带 privileged feedback 的 self-teacher | 不需要 7B/8B 教师 | 对反馈质量和 privileged context 依赖大 |
| F. 教师退休 | 早期提供 OPD | 联合训练后纯 RL | 降低推理与训练成本，避免教师封顶 | 需要可靠的成功率和 divergence 阈值 |

### 0.5 最推荐的实验版本

第一版采用 B+C 的折中：

```text
Teacher-0
  Qwen 7B/8B Instruct
  → 少量环境 schema SFT

Teacher-1
  Teacher-0 + verifier RL

Teacher-2
  Teacher-1 + student-induced prefix RL

Student-1
  Qwen 1.5B/1.7B + schema SFT

Student-2
  Student-1 在自己的 rollout 上 OPD

Student-3
  Student-2 + GRPO/DAPO
  OPD 保留为逐步衰减的辅助 loss

Student-4
  Student-3 达到教师成功率的约定比例
  → RetireOPD，停止教师蒸馏
```

具体门控：

```text
teacher_success_normal
  ≥ 明显高于 student 当前成功率

teacher_success_student_prefix
  ≥ 明显高于 student 自己从同一 prefix 继续的成功率

teacher_token_agreement
  在关键工具动作 token 上足够稳定

student_success_on_teacher_states
  随 OPD 持续上升
```

如果第二个指标不达标，继续训练教师比继续堆 OPD 更有效。

### 0.6 教师需要怎么调

教师训练数据应按来源混合：

```text
正常题目前缀
  学习标准任务求解

学生失败前缀
  学习识别错误房间、错误设备、错误参数并恢复

学生成功前缀
  学习保持正确动作，不因 OPD 把正确行为改坏

安全/非法前缀
  学会拒绝危险动作并走安全恢复路径
```

教师 RL 的 reward 与最终学生环境保持一致：

```text
final_success
+ progress_delta
- safety_violation
- invalid_action
```

不要只用“教师独立做题准确率”选教师 checkpoint。还要测：

```text
从学生错误 prefix 继续的最终成功率
关键工具名 token 的准确性
第一次纠错所需步数
安全违规率
```

### 0.7 OPD 的 KL 方向怎么选

```text
reverse KL
  mode seeking
  学会教师最可信的动作模式
  适合工具动作、精确 schema

forward KL
  mass covering
  倾向覆盖教师多个合理模式
  适合后续还要 RL 探索
```

`RL Starts before RL` 的实验中发现 reverse KL 在 RL 前更强，进入 RL 后 forward KL 反超。实际应固定其他变量，比较：

```text
OPD 预训练: reverse KL
RL 后 OPD: forward KL
```

### 0.8 学生端 OPD 的更新权重

不应让所有 token、所有 step 等权：

```text
λ_step =
  base_weight
  * tool_action_criticality
  * exp(-step_divergence)
  * teacher_reliability
```

具体规则：

```text
学生与教师分布接近
  → 提高 OPD 权重

学生已经走错房间或工具
  → 降低后续 token 的教师权重
  → 让 verifier/RL 决定

教师在该 prefix 上继续失败
  → 该 step 不提供 OPD

学生已经达到教师成功率
  → 自动衰减到 0
```

这部分最接近 SOD 和 RetireOPD 的组合。

### 0.9 最终建议

```text
不要只做大模型 SFT → 固定轨迹蒸馏 → 小模型 SFT
也不要只做标准 OPD → 停止

实际主路线
  教师 SFT
  → 教师 RL
  → 教师适应学生错误 prefix
  → 学生 schema SFT
  → 学生 on-policy OPD
  → 学生 RLVR
  → OPD 衰减 / teacher retirement
```

师资算力有限时，第一版先跑：

```text
Teacher SFT → Teacher RL
Student SFT → Student OPD → Student RL
```

等观察到教师在学生 prefix 上纠错差，再增加 Prep-OPD；
等观察到 OPD 压制学生探索，再加入 SOD 式 step weighting 与 RetireOPD。

## 1. 先澄清 OPD 与 SFT

```text
普通 SFT
  使用固定教师轨迹
  学生模仿教师已经走过的状态

OPD
  学生自己生成轨迹
  教师在学生实际到达的状态上给 token-level 监督
```

典型目标：

```text
L_OPD =
  E_{x, y~π_student}
  Σ_t D(
    π_teacher(· | x, y_<t)
    ||
    π_student(· | x, y_<t)
  )
```

OPD 解决的是 exposure bias：

```text
学生走到教师轨迹中不会出现的位置
→ 普通 SFT 没有该位置的监督
→ OPD 让教师继续评价并纠错
```

标准 token-level OPD 需要教师 logits 或 log-probabilities。只有教师文本输出、没有 logprob 的 API 不能直接计算该 KL，只能退回偏好、筛选或反馈蒸馏。

## 2. OPD 帮助 RL 的五种方式

### 2.1 先做 OPD，再进入 RL

论文 `RL Starts before RL`（arXiv:2609.28145）比较三条路径：

```text
直接 RL
SFT → RL
OPD → RL
```

结论是 OPD 初始化后的学生，在相同 RL 配置下最终表现更高。即使 OPD 刚结束时 top-1 accuracy 提升不大，后续 RL 仍可能更好。

解释是 OPD 让学生分布更接近教师的推理路径，同时保留多样候选，给 RL 留下可优化空间。

KL 方向也有阶段差异：

```text
RL 之前
  reverse KL OPD 通常更好

进入 RL 后
  forward KL OPD 可能反超
```

因此不应只做一次 OPD 后丢掉 KL 方向的影响，最好把 `pre-RL` 与 `RL` 阶段分开调。

### 2.2 OPD 当 dense credit

GRPO 只有 episode 或 answer 的标量奖励：

```text
答案错误 → 0
答案正确 → 1
```

KDRL（arXiv:2506.02208）把 GRPO 与 KD 放进统一目标：

```text
L = L_RLVR + λ L_KD
```

这样学生在探索时同时接受：

```text
环境 reward：任务是否成功
教师分布：哪些 token 更像高质量推理
```

适合奖励稀疏、但教师推理分布可靠的任务。

### 2.3 OPD 在 RL 中逐步提供监督

SOD（arXiv:2605.07725）专门研究小模型 tool-integrated reasoning。

标准 OPD 的问题是：

```text
学生调用错工具
→ 后续状态越来越偏离教师
→ 教师在错误状态上的 token 监督越来越不可靠
```

SOD 在每个 step 比较学生和教师 divergence：

```text
step 偏离小
  保留较强蒸馏

step 偏离大、工具已出错
  降低教师权重
  让 RL/verifier 主导
```

论文在数学、科学和代码任务上使用 0.6B 学生，AIME 2025 达到 26.13%。

代码：

```text
https://github.com/YoungZ365/SOD
```

### 2.4 学生和教师互相训练

CoDistill-GRPO（arXiv:2605.08873）同时训练：

```text
小模型
  从大模型分布获得 on-policy distillation reward

大模型
  使用小模型 rollout 做 importance reweighted GRPO
```

具体结果：

```text
Qwen2.5-Math-1.5B
  比 base 提升超过 11.6 个点
  比标准 GRPO 在 Minerva 再高 6 个点

Qwen2.5-Math-7B
  用 1.5B 的 rollout 训练，性能接近标准 GRPO
  生成成本约降低 18%
```

适合同时拥有小/大模型，又希望共享 rollout 成本的团队。

### 2.5 自蒸馏直接补零优势组

SIPO（arXiv:2609.36742）用环境 reward 给更新定方向，用 self-teacher 重新分配 token credit。

核心做法：

```text
同一 prompt 采样多条 rollout
按环境 reward 标记成功/失败
构造两种教师上下文
  正确参考 + 某些错误
比较两种 self-teacher 的 token 概率差
得到 token-level credit
reward 决定更新方向
self-teacher 只在 token 上分配权重
```

论文明确说明：

```text
即使整组所有 rollout 都失败
GRPO group advantage 为 0
SIPO 仍可提供 token-level learning signal
```

这是解决全错组最直接的新路线之一，但 2026-09 才发布，成熟度仍需外部复现。

## 3. RL 帮助 OPD 的方式

### 3.1 用 RL 训练“能纠正学生前缀”的教师

论文 `How Should Teachers Be Prepared?`（arXiv:2610.04950）指出：

```text
教师独立解题很强
≠
教师能从学生错误前缀继续解题
```

具体例子：

```text
学生状态
  查询客厅状态
  错误地选择卧室空调

普通教师
  独立做题很强，但接到这个错误前缀后
  不知道如何把状态纠回来

Prep-OPD 教师
  先用 RL 在学生诱导状态上训练
  学会从错误前缀继续并纠正
```

方法：

```text
固定 student prefixes
→ 教师在这些前缀后继续
→ 环境或答案 verifier 给最终正确性
→ RL 训练教师
→ 用训练后的教师做 OPD
```

实验使用 Qwen3-4B teacher，Qwen3-0.6B/1.7B student，1.7B 学生平均准确率高于标准 OPD 8.28 个点。

这直接回答了“RL 帮 OPD”：

```text
RL 不只训练学生
也训练教师在学生的 OOD 状态上保持可靠
```

### 3.2 训练后的 RL 教师再蒸馏

`Transfer-Stratified On-Policy Distillation for RL-Improved Reasoning Teachers`（arXiv:2610.05974）研究 RL 提升后的教师如何迁移给学生。核心观察是：

```text
RL teacher 的增益不是对所有学生状态均匀存在
某些步骤/状态更容易迁移
需要按状态分层蒸馏
```

这说明“先 RL 教师，再 OPD 学生”不能简单使用所有 token 相同权重。

### 3.3 OPD 后再用 RL 精修

OPDSearch+（arXiv:2608.24310）采用：

```text
Stage 1
  学生和真实搜索环境交互
  冻结的 instruct teacher 做 on-policy forward KL

Stage 2
  用 RL 在蒸馏后的策略上继续优化
```

3B 学生在多跳 QA 上超过已有 3B RL baseline。关键结论：

```text
OPD 改变学生策略分布
让后续 RL 到达单独 RL 无法到达的区域
```

## 4. 其他关键 2026 方法

| 方法 | 方向 | 机制 | 小模型关联 |
| --- | --- | --- | --- |
| OPSD | 自蒸馏 | 同一模型分别带/不带 privileged answer，做 token KL | 自教师，不需要更大模型 |
| SDPO | 自蒸馏 + RL | 把运行错误、judge 反馈转成 self-teacher | rich feedback 环境 |
| SIPO | 自蒸馏 + RL | 用成功/失败上下文构造 contrastive self-teacher | 全错组也可提供 token credit |
| SEED | 自进化 OPD | 从完成轨迹提取 hindsight skills，再蒸馏回策略 | agent 多轮 |
| GRSD | group self-distillation | 对同组成功/失败轨迹生成反思，修正 turn advantage | agent 多轮 |
| RetireOPD | OPD + RL | 先 RL 训练 skill teacher，学生联合训练，教师自动退出 | 1.5B~7B agent |
| POPO | positive-only | 只用成功 rollout 训练，Siamese policy 稳定 | 需要至少少量正样本 |
| TS-OPSD | policy reheating | 把高温采样分布蒸馏回参数，恢复熵 | 熵塌缩后 |
| TreeOPSD | tree-aware posterior | 共享前缀分支后反传终局 reward，再形成 self-teacher | 长程 agent |
| IW-OPD | token reweighting | 对后期高 divergence token 降权 | OPD 长轨迹 |

## 5. 用一个家庭任务看差异

学生 1.5B rollout：

```text
用户：客厅有点闷
→ 查询客厅状态
→ 设置卧室空调 24°C
→ 报告完成
```

环境结果：

```text
卧室温度改变
客厅目标未完成
reward=0
```

不同方法分别做什么：

```text
Prep-OPD
  先用 RL 训练 4B 教师：
  “看到学生错误地选了卧室空调，应该从当前状态改调客厅空调”
  再让教师对学生 token 做监督

SOD
  发现第一次工具调用后 divergence 已经很大
  降低后续错误状态上的教师权重
  verifier 对非法/错误房间保持主导

RetireOPD
  早期教师提供 step/token 指导
  学生成功率达到教师的一定比例后
  自动撤掉教师，只保留 RL

SIPO
  整组四条轨迹全是 0
  GRPO advantage=0
  但正确答案上下文和错误上下文产生不同 teacher logprob
  用差值给每个 token 分配 credit

CoDistill-GRPO
  1.5B 从 7B 的 on-policy KD reward 学习
  7B 同时用 1.5B rollout 和 importance weighting 更新

TreeOPSD
  保留“查询客厅状态”的共享前缀
  在设备选择处分叉
  把终局 reward 反传到不同动作
```

## 6. 对小模型训练的建议架构

```text
小模型 policy
  0.6B~1.7B
  不生成 Thinking
  只生成工具动作或单轮答案

教师
  可选 4B~7B
  需要 logits / log-probs
  也可用带 privileged answer 的 self-teacher

环境
  给出 progress、success、safety、first_error

联合目标
  L = L_RLVR + λ_step * L_OPD
  λ_step 按 step divergence、工具合法性、progress 调整
```

训练顺序：

```text
阶段 1
  SFT / RAFT 保证格式和少量成功

阶段 2
  OPD 给学生更好的初始分布

阶段 3
  RLVR + OPD 联合训练
  OPD 只在教师可靠的 step 权重较高

阶段 4
  teacher retirement
  当学生接近教师成功率或 KL 不再下降
  退化为纯 RL
```

## 7. 研究成熟度

| 方法 | 成熟度 | 原因 |
| --- | --- | --- |
| GKD / MiniLLM / DistiLLM | 高 | 经典 OPD 基础，已有大量蒸馏实验 |
| KDRL | 中 | 统一 KD+RL 目标清楚，仍需按任务调 λ |
| SuperRL | 中 | 全零 rollout 回退 SFT，工程上直接可用 |
| RL Starts before RL | 中 | 明确回答“先 OPD 再 RL”，2026 新证据 |
| CoDistill-GRPO | 中 | 1.5B/7B 有直接结果，依赖大模型 |
| SOD | 中 | 0.6B agent 有结果，step-wise 权重合理 |
| RetireOPD | 中低 | 1.5B~7B agent 覆盖强，2026-09 很新 |
| Prep-OPD | 中低 | 教师适应学生状态的问题非常关键 |
| SIPO / SDPO / SEED / TreeOPSD | 研究前沿 | 自蒸馏与 token credit 方向新，需独立复现 |

## 8. 结论与建议

OPD 这一方向确实已经成为小模型 RL 的活跃研究点，核心原因很具体：

```text
RL 只有稀疏 outcome reward
→ 难以给中间 token credit

普通 SFT 只有固定教师轨迹
→ 学生推理时容易进入教师没覆盖的状态

OPD
→ 在学生自己的轨迹上给 dense teacher supervision
```

对当前 Simuhome 小模型，优先尝试：

```text
1. 有 4B~7B 教师
   OPD 预训练 → GRPO/DAPO
   或 KDRL/CoDistill-GRPO 联合训练

2. 多步工具调用
   SOD 式 step-wise OPD
   对高 divergence 和工具错误步骤降权

3. 全错组很多
   SIPO 式 self-teacher 或 SuperRL 式全零回退 SFT

4. 教师从学生错误前缀继续时不可靠
   Prep-OPD：先用 RL 训练教师在 student-induced states

5. 学生逐渐接近教师
   RetireOPD：自动撤掉教师，回到纯 RL
```

最需要避免的是：

```text
直接模仿固定教师长轨迹
教师不看学生 prefix
所有 token 相同 KL 权重
学生已经学会后仍强加教师约束
```

## 9. 参考

```text
GKD                           arXiv:2306.13649
MiniLLM                       arXiv:2306.08543
DistiLLM                      arXiv:2402.03898
KDRL                          arXiv:2506.02208
SuperRL                       arXiv:2506.01096
OPSD                          arXiv:2601.18734
SDPO                          arXiv:2601.20802
POPO                          arXiv:2605.06650
SOD                           arXiv:2605.07725
CoDistill-GRPO                arXiv:2605.08873
IW-OPD                        arXiv:2606.22600
TS-OPSD                       arXiv:2606.00755
SEED                          arXiv:2607.14777
GRSD                          arXiv:2607.28076
OPDSearch+                    arXiv:2608.24310
RetireOPD                     arXiv:2609.20784
RL Starts before RL           arXiv:2609.28145
SIPO                          arXiv:2609.36742
Prep-OPD                      arXiv:2610.04950
Transfer-Stratified OPD       arXiv:2610.05974
TreeOPSD                      arXiv:2610.23181
```

公开代码：

```text
OPSD       https://github.com/siyan-zhao/OPSD
SEED       https://github.com/jinyangwu/SEED
SOD        https://github.com/YoungZ365/SOD
EasyOPD    https://github.com/lds-ustc/EasyOPD
MiniLLM    https://github.com/microsoft/LMOps/tree/main/minillm
```
