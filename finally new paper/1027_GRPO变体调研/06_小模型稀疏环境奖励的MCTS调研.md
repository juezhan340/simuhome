# 小模型、稀疏环境奖励与 MCTS 调研

核验时间：2026-10-27。筛选目标是 1.5B~4B 策略、端侧短输出、环境 verifier 奖励、多步 rollout，且经常出现全错或全对组。

## 1. 先明确 MCTS 能解决什么

假设同一家庭任务采样四次：

```text
A  客厅空调打开，但窗户没关
B  误把卧室空调打开
C  只打开客厅窗户
D  没执行动作，直接回复“已完成”
rewards = [0, 0, 0, 0]
```

MCTS 可以：

```text
保留共同有效前缀
探索不同 Agent 动作
优先扩展更接近目标的状态
找到罕见成功轨迹
把成功/失败分支转成训练数据
用子树成功率产生中间价值
```

仅靠终局 0/1 的 MCTS 仍然无法区分所有失败叶：

```text
所有叶 R=0
→ Q 全部相同
→ UCB 只剩均匀探索
```

因此小模型全错时，需要 MCTS 与 progress、process reward、step-Q 或 SFT 冷启动组合。

## 2. 广泛调研后的方法地图

| 方法 | 规模与证据 | 输入条件 | 产物 | 对小模型 rollout 的判断 |
| --- | --- | --- | --- | --- |
| rStar-Math | Phi3-mini-3.8B、Qwen2.5-Math-7B | 最终答案可验证、可训练 process model | 成功轨迹、step preference、policy/PRM 自进化 | 最适合小模型 MCTS 自训练，但训练成本高 |
| rStar mutual | 7B 左右小模型 | 可让两个同规模模型互相验证 | 高一致轨迹 | 环境 verifier 可替代第二个模型 |
| MCTS-SQL | Qwen2.5-Coder-1.5B | 多步结构化生成、共享前缀 | 更好的 SQL 和搜索数据 | prefix cache 最适合端侧慢 decode |
| Step-Level Q | Phi-3-mini | 环境动作可比较 | step-level Q 标签和轻量裁判 | 适合全错时学习动作排序 |
| SRA-MCTS | 2B、8B、14B | 小模型自生成推理 | 成功轨迹和 SFT 数据 | 适合无大模型教师的冷启动 |
| ReST-MCTS* | 中等规模推理模型 | 最终正确性 oracle | process reward + policy 数据 | 适合从极少数成功反推中间价值 |
| Agent-R | 中小 agent | 有失败轨迹和 MCTS 树 | first-error recovery 数据 | 适合前缀正确、后段出错 |
| Agent Q | 大模型和 API agent 为主 | 可做 guided MCTS 和 critique | DPO 偏好对 | 方法值得借鉴，在线成本高 |
| HomeFlow MCTS-Flow | Qwen3-4B/8B | 多轮环境、blueprint verifier | 多轮成功轨迹、难度统计 | 最贴近当前家庭环境 |
| Tree-OPO | 大模型推理 | 树前缀与 GRPO | prefix-aware advantage | 用于树内训练，复杂度较高 |
| LATS | GPT-4 等大模型 | 每节点 LLM value/reflection | 推理时搜索路径 | 小模型多次调用容易过贵 |
| Search-agents best-first | GPT-4o Web agent | 环境状态可比较 | 一条或少量成功路径 | 找路快，value 依赖较高 |
| HyperMCTS | 27B 等较大 backbone | 长程 agent、跨轨迹复用 | 训练无关的搜索树 | 2026-09 新，暂列观察 |

## 3. 最适合先做的五条路线

### 3.1 rStar-Math：小模型 MCTS 自进化

论文 `arXiv:2501.04519` 的结构：

```text
Policy SLM
  → MCTS 生成多条推理

Process reward model
  → 给中间步骤价值

成功 trace
  → 训练 policy

步骤偏好
  → 训练 process model

下一轮
  → 更强的 policy 和 process model 再做搜索
```

论文报告：

```text
Phi3-mini-3.8B     MATH 41.4% → 86.4%
Qwen2.5-Math-7B    MATH 58.8% → 90.0%
```

迁移到家庭任务：

```text
MCTS 不只看“最后失败”
它给中间状态估计：

查询客厅状态 → 关闭窗户 → 设置客厅空调
  未来最终成功概率较高

查询客厅状态 → 设置卧室空调
  未来最终成功概率接近 0
```

适合离线生成数据，部署时把搜索能力蒸馏回普通 policy。

官方仓库：[microsoft/rStar](https://github.com/microsoft/rStar)，使用 `rStar-math` 分支。

### 3.2 MCTS-SQL：1.5B 小模型和 prefix cache

论文 `arXiv:2501.16607` 针对一次生成质量差、多次搜索又太慢的问题，关键工程是 token-level prefix cache。

具体例子：

```text
共享部分
  system prompt
  当前客厅状态
  用户说“有点闷”

候选动作
  A1 关闭客厅窗户
  A2 设置客厅空调 24°C
  A3 设置卧室空调 24°C
```

同一历史只 prefill 一次，三个短动作分别 decode。论文中 Qwen2.5-Coder-1.5B 超过 ChatGPT-3.5。

这条路线最适合当前端侧环境，因为收益直接落在 decode 成本，不需要额外的大 value model。

### 3.3 Step-Level Q：用 MCTS 造一个小型动作裁判

论文 `arXiv:2409.09345` 用 MCTS 产生 step-level Q 数据，再训练另一个 LLM 作为 Q 模型。

家庭例子：

```text
状态
  客厅 29.5°C，窗户开着，卧室有婴儿

动作 Q
  关闭客厅窗户          0.91
  设置客厅空调 24°C     0.72
  打开客厅窗户          0.12
  设置卧室空调 24°C     0.01
```

实际训练流程：

```text
MCTS 产生状态-动作-结果
→ 拟合 step preference / Q
→ 得到 0.5B~3B 动作裁判
→ 策略只生成候选动作
→ Q 模型选动作
```

论文中 Phi-3-mini 使用 step-Q 后在 WebShop 提升 103%。部署时不需要保留搜索树，适合端侧。

### 3.4 SRA-MCTS：2B/8B 小模型自造成功数据

论文 `arXiv:2411.11053` 使用模型自身做 MCTS，不依赖 70B 教师。实验覆盖 Gemma-2-2B、Llama-3.1-8B、Qwen2.5-14B。

代码任务例子：

```text
2B 模型第一次生成的代码无法通过测试
  ↓
MCTS 探索不同中间推理和代码结构
  ↓
执行器筛选可运行且通过测试的轨迹
  ↓
把自然语言推理和代码一起做 SFT
```

论文的一个重要观察是：小模型中间评估能力弱，初期收益更多体现在 pass@10 和多样性；模型变强后，pass@1 改善才更明显。

因此全错时，MCTS 的第一目标是扩大可执行候选和生成冷启动数据，不能期待一次搜索后解决所有问题。

官方仓库：[DIRECT-BIT/SRA-MCTS](https://github.com/DIRECT-BIT/SRA-MCTS)。

### 3.5 HomeFlow MCTS-Flow：最贴近当前家庭环境

论文 `arXiv:2606.01230`：

```text
User 节点和 Agent 节点交替
k_agent > k_user
HomeEnv 执行动作
blueprint verifier 回传终局成功
成功路径做 SFT
之后接 step-wise RLVE
```

具体树：

```text
用户：“屋里有点闷”
│
├─ Agent 调卧室空调
│  └─ 卧室温度改变 → 失败
│
└─ Agent 先查客厅设备
   ├─ 打开窗户
   │  └─ 客厅凉了但窗户仍开 → 失败
   └─ 调客厅空调
      └─ 关闭窗户 → 成功
```

它适合直接迁移到 SimuHome，因为树中的动作就是环境 API 调用，value 来自 verifier，不依赖大模型自评。

## 4. 直接解决全错的其他机制

### 4.1 Agent-R：修复第一条坏动作

论文 `arXiv:2501.11425`。

```text
失败轨迹
  查询客厅状态
  查询客厅设备
  设置卧室空调      第一次错误
  报告完成
```

MCTS 在同一父节点下找到：

```text
查询客厅设备
→ 设置客厅空调
→ 关闭窗户
```

Agent-R 把错误动作及其后续替换为正确后缀，得到“如何从错误状态恢复”的训练样本。

适合前缀大部分有效、只在后段出错的轨迹。它能从失败数据中提取信息，但前提是 MCTS 找到了正确替代路径。

### 4.2 GRPO-RoC：强制保留成功与失败

rStar2-Agent 的 `GRPO-RoC` 配置直接拒绝 equal-reward group：

```text
reject_equal_reward=True
min_zero_reward_trace_num=2
min_non_zero_reward_trace_num=2
```

具体例子：

```text
[0,0,0,0] → 不训练
[1,1,1,1] → 不训练
[0,0,1,1] → 进入 GRPO
```

成功轨迹再按工具错误率、答案格式等质量指标重采样。该论文的完整模型是 14B，但“保证 mixed group”这一采样策略可以迁移到更小模型。

论文 `arXiv:2508.20722`，仓库为 [microsoft/rStar](https://github.com/microsoft/rStar)。

### 4.3 Tree-OPO：不同前缀不能直接做 group relative

论文 `arXiv:2509.09284`。

```text
前缀 A
  查询客厅状态 → 关闭窗户

前缀 B
  查询客厅状态 → 打开窗户
```

这两个节点看起来来自同一 root，但当前状态不同，未来期望回报也不同。直接把 A、B 下的后续动作放进一个 GRPO 组会产生 prefix bias。

最简单做法是只对完整 root-to-terminal 轨迹做 GRPO，保证组内初始任务一致。需要训练内部节点时，采用 Tree-OPO 式 prefix-aware advantage。

### 4.4 ReST-MCTS*：从终局成功反推中间价值

论文 `arXiv:2406.03816`。

```text
节点 A
  子树 20 个终局中 8 个成功
  process value ≈ 0.4

节点 B
  子树 20 个终局中 0 个成功
  process value = 0
```

即使当前完整 rollout 都是 0，A 仍应优先扩展。该思路适合“少量成功、多个中间步骤”的稀疏奖励环境。

官方仓库：[THUDM/ReST-MCTS](https://github.com/THUDM/ReST-MCTS)。

## 5. 不建议优先采用的路线

```text
LATS
  每节点依赖 LLM value 和 self-reflection
  小模型做多次长输出时成本过高

Agent Q 完整在线流程
  需要 guided MCTS、critique 和 DPO
  适合离线造数据，不适合端侧每次交互都跑

HyperMCTS
  跨轨迹超图复用有价值
  2026 新方法，当前证据以较大 backbone 为主

AlphaZero / MuZero 全量路线
  需要大量环境步和价值训练
  与短动作、慢 decode、可恢复沙盒有限的设置不匹配
```

Best-first 比完整 MCTS 更适合“先找一条成功路径”：它按环境状态价值优先展开，树中回传和探索分配较少。代价是更依赖 value 排序。

## 6. 小模型 rollout 预算

推荐先优化以下成本，再增加搜索节点：

```text
共享 system/history 的 KV prefix
无 Thinking
短 JSON action
Agent 节点 k=3，User 节点 k=1
失败路径早停
按 state_hash 去重
环境 step 并行
固定 node budget
```

离线搜索与部署分开：

```text
训练阶段
  MCTS 找成功、失败、recovery 和 step value

部署阶段
  普通 policy 单次生成
  可选小型 step-Q 排序
```

这比在端侧保留完整 MCTS 更现实。

## 7. 推荐实施路线

```text
阶段 1
├─ 统计成功率、first_error_step、max_progress
├─ 用 best-first 或小 MCTS 寻找罕见成功
└─ 成功轨迹做 SFT

阶段 2
├─ 同前缀成功/失败做 DPO
├─ 首错位置做 Agent-R recovery
└─ 对全对任务增加新约束或降权

阶段 3
├─ 子树成功率作为 process value
├─ 训练轻量 step-Q
└─ 用 Q 指导新的搜索

阶段 4
├─ GRPO-RoC 强制 mixed group
├─ 完整 episode 做 GRPO/RLOO/DAPO/GSPO
└─ 异步严重时再启用 VESPO
```

## 8. 选型结论

```text
端侧 decode 最优先
  MCTS-SQL 的 prefix cache

全错时先找成功轨迹
  best-first / 小 MCTS / SRA-MCTS

需要中间动作价值
  rStar-Math / ReST-MCTS* / Step-Level Q

失败轨迹前缀可复用
  Agent-R

成功和失败都很少
  GRPO-RoC 强制 mixed group

多轮家庭环境
  HomeFlow MCTS-Flow

跨前缀树内训练
  Tree-OPO
```

核心边界只有一条：MCTS 提高找到成功路径和制造中间监督的能力；若任务、reward 或搜索价值对所有轨迹都完全相同，它也无法单独解决零方差。

## 9. 论文与项目

```text
rStar-Math          arXiv:2501.04519   microsoft/rStar
rStar mutual        arXiv:2408.06195
ReST-MCTS*          arXiv:2406.03816   THUDM/ReST-MCTS
MCTS-SQL            arXiv:2501.16607
SRA-MCTS            arXiv:2411.11053   DIRECT-BIT/SRA-MCTS
Step-Level Q        arXiv:2409.09345
Agent-R             arXiv:2501.11425
Tree-OPO            arXiv:2509.09284
LATS                arXiv:2310.04406   lapisrocks/LanguageAgentTreeSearch
Search-agents       arXiv:2407.01476   kohjingyu/search-agents
Agent Q             arXiv:2408.07199
rStar2-Agent/RoC    arXiv:2508.20722   microsoft/rStar
HyperMCTS           arXiv:2609.33920
HomeFlow            arXiv:2606.01230
```
