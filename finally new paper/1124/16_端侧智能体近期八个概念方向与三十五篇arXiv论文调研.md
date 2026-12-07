# 端侧智能体近期研究：八个概念方向与三十五篇arXiv论文

最后修改：2026-11-26 22:10（Asia/Shanghai）

这次将检索范围扩展到手机、个人电脑、Jetson、可穿戴辅助、GUI操作和通用工具Agent，不以智能家居关键词筛选。共纳入35篇：29篇构成八组核心方向，另有6篇用于端云协作、总体论点及评测边界的对照。相对06—15文档已索引的arXiv条目，本轮新增28篇。重点是2026年5—11月，少量更早工作用于说明背景；“最近”不自动等于“更适合”，也不按引用量或热度排名。

本轮逐篇核对arXiv摘要与版本页面，对Agent-X、PastForward、MobiInfer、MobileExplorer、PalmClaw、ProcAgent、Coco、TGL等重点进一步读取方法、实验或附录。表中分别记录原方法与部署证据，没有把35篇都声称为完整精读。日期按页面Submitted字段照录，版本更新单列；个别编号月份与该字段不吻合，例如MobiInfer、ProcAgent、MemArena，正式引用时应继续核对版本史，不能单凭编号月份判断首发时间。下文的例子和研究方案属于我们的推演，不冒充论文样本或已验证新颖性。

**这轮最值得关注的变化，是研究开始利用Agent自己的工作负载与状态结构：复用已做过的计算，提前处理可验证的下一步，用轻量模型决定何时调用语言模型，再利用执行后果训练较小策略。** 这些机制比只写“采用Harness”更具体，也能分别对应真实的计算、交互或学习问题。

## 0. 八个概念先看全貌

下面的中英文概念名是对论文机制的归组，并非八个都由某一篇论文首次命名。每组保留原论文名称，便于继续检索。

| 概念方向 | 相比普通小模型Agent，研究变量增加在哪里 | 代表工作 | 需要注意的边界 |
|---|---|---|---|
| 1．原生工具优先的端侧Agent（Native / Tool-first Agents） | 从逐步操作GUI，转向直接调用有状态、可验证的设备能力 | PalmClaw、MobilePA-Bench、IFFC | 框架在手机不代表模型推理在手机 |
| 2．Agent工作负载感知推理与计算复用（Agent-aware Inference / Computational Experience Reuse） | 把重复前缀、输出结构、历史计算和跨步等待作为优化对象 | Agent-X、MobiInfer、PastForward、SchemaWeaver | 缓存与词表特化有各自适用条件；速度指标不同 |
| 3．小动作专家与反馈驱动后训练（Action-specialized Models / Feedback-grounded Training） | 细分局部能力，或利用后见证据、偏航状态训练策略 | GoClick、GHD、SOD、SGCD | 多篇属于服务器训练方法，尚未证明手机部署收益 |
| 4．异步推测交互与按需验证（Asynchronous / Speculative Interaction / Propose-and-Verify） | 推理、外部等待和轻量观察可以重叠，昂贵验证由事件触发 | Speculative Interaction Agents、MobileExplorer、ProcAgent、RACE-Sched | 提前计算与提前产生真实副作用必须区分 |
| 5．轻量触发的主动个性化Agent（Learned Triggers / Local Proactive Agents） | 研究何时唤醒模型、用哪些上下文、何时主动帮助 | TGL、Coco、ProactiveMobile、Affective Agent | 主动性改变任务边界；电脑级本地也不等于手机 |
| 6．预算约束的经验记忆与长期适应（Budgeted Experience Memory） | 记忆容量、有效期、效用和更新成为系统状态 | CURATOR、MemArena、Me-Agent | 改外部记忆与在线更新模型权重是不同机制 |
| 7．实机反馈驱动的模型与部署协同（Device-in-the-loop Adaptation） | 手机实际引擎、量化、算子、缓存和硬件能力进入设计循环 | Mobile AI Factory、EngineAgent、TierKV、MixMoMo | 后两篇属于推理基础设施，不是完整Agent方法 |
| 8．有状态执行治理与编译式策略（Stateful Guardrails / Compiled Invocation Policies） | 将候选动作与设备效果之间的准入、确认和证据显式化 | MobileGrail、MATE、Edge Skillguard | 护栏自身也可能很慢；模块时延不等于任务总时延 |

## 1. 原生工具优先：减少“为了操作界面而推理”

这一方向的核心是让Agent接触更直接的能力边界。GUI通常要求看屏幕、定位元素、点击、再看屏幕；API或设备工具允许一次表达“创建日历事项”“读取联系人”这样的业务动作。它改变了每一步的动作空间与可观测反馈，可能同时影响可靠性、推理轮数与迁移成本。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P01 · [PalmClaw: A Native On-Device Agent Framework for Mobile Phones](https://arxiv.org/abs/2607.13027)；首发字段：2026-07-14 · [PDF](https://arxiv.org/pdf/2607.13027) | 在Android原生应用内维护会话、记忆、Skills与执行循环，将设备能力暴露成带参数和结构结果的工具，减少经GUI绕行。 | 原生框架与工具在手机，LLM使用远端API；全文§3.1、§4.1明确。其17.7秒平均任务时间也不能当作纯本地低延时证明。 |
| P02 · [MobilePA-Bench: Benchmarking Mobile Planner Agents on Complex Real-World Tasks](https://arxiv.org/abs/2608.23035v3)；首发字段：2026-08-24；本轮v3 · [PDF](https://arxiv.org/pdf/2608.23035v3) | 在有状态应用沙盒中统一评估工具、记忆、Skill和子Agent，按任务选择工具调用、状态变化或行为证据检查器。 | 按10月19日v3：1,705任务、212工具；在线RL基线为27B级。移动规划场景，不等于手机模型实测。 |
| P03 · [Small Reasoning Models are Instruction Followers in Function Calling](https://arxiv.org/abs/2608.22472)；首发字段：2026-08-23 · [PDF](https://arxiv.org/pdf/2608.22472) | IFFC将函数调用交给专用小模型，以普通指令跟随形式表达调用任务，比较原生工具调用、提示调用和量化下的效果。 | 实验包含Qwen3-0.6B等；本轮核到函数调用与量化实验，未核到完整手机Agent的执行时间。 |

**例子。** 同样是“把明天下午的安排加到日历”，GUI路径可能包含打开应用、切换日期、寻找按钮、填写多个界面；工具路径可以直接调用带日期、标题等参数的创建接口，再检查日历状态。节省来自减少界面中间步骤，不能归因于每个token生成得更快。PalmClaw是很有用的例子，但它使用远端LLM，不能直接作为我们的纯本地速度基线。

```text
GUI循环：截图 → 定位／推理 → 点击／填写 → 新截图 → 再推理
工具循环：当前需求＋能力契约 → 业务调用 → 状态或结果检查
```

**对我们意味着什么。** 统一MCP与这条方向有直接联系，但“用统一工具代替品牌插件”本身并不足以体现新意。可进一步研究能力契约是否减少生成负担、是否帮助新设备组合迁移，以及工具调用的结果能否与真实任务目标对齐。MobilePA-Bench尤其值得借鉴其按不同任务选验证证据的方式，避免把“工具名和参数正确”当作所有任务完成的统一标准。

## 2. 工作负载感知推理：把Agent特有的重复结构变成计算收益

这组与我们之前关注的prefill、decode最直接相关。它们没有把Agent看成彼此独立的一批文本请求，而是利用稳定工具说明、轨迹上下文、结构输出和重复操作。尤其值得注意的是，有些草稿来自查表或历史输出，不需要另加载一个草稿语言模型；另一些收益来自跨步骤复用计算，而非单纯提高单次decode吞吐。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P04 · [Agent-X: Full Pipeline Acceleration of On-device AI Agents](https://arxiv.org/abs/2605.10380)；首发字段：2026-05-11 · [PDF](https://arxiv.org/pdf/2605.10380) | PromptWeaver重组示例以提高前缀缓存复用；ExSpec用n-gram查表提供草稿，并在不划算时退回普通decode，无需额外草稿LLM。 | Mac mini M4 Pro、TinyAgent-7B为主，另测1.1B；报告完整加速约1.61倍。不是手机或Jetson原始实测。 |
| P05 · [SchemaWeaver: Accelerating On-Device Mobile Agentic AI via Schema-Guided Parallel LLM Decoding](https://arxiv.org/abs/2610.17436)；首发字段：2026-10-12 · [PDF](https://arxiv.org/pdf/2610.17436) | 将已知工具schema变成固定骨架，并行生成多个必需参数值，重组调用并对齐KV；处理可选参数及只读工具的提前调用。 | 有OnePlus 12R、Pixel 7等手机测量；假设工具已选，主要加速调用生成，不覆盖整个Agent决策过程。 |
| P06 · [MobiInfer: Accelerating On-Device GUI Agents with Workload-Aware Inference](https://arxiv.org/abs/2611.08496)；首发字段：2026-08-11 · [PDF](https://arxiv.org/pdf/2611.08496) | 结合轨迹前缀复用、按输出阶段的词表特化及schema引导n-gram推测；动作标签、坐标等敏感字段保留目标模型生成。 | MNN、2B/4B模型、OnePlus 13等三台Android；平均任务加速约2.4倍。词表特化是近似策略，不能一概称完全无损。 |
| P07 · [PastForward: Faster On-Device GUI Agents via Computational Experience Reuse](https://arxiv.org/abs/2609.32166)；首发字段：2026-09-26 · [PDF](https://arxiv.org/pdf/2609.32166) | 把历史输出当多token提议并验证；利用历史界面转移提前算下一步，只有预测与观察匹配才保留计算，并复用KV。 | 2B VLM在Jetson Orin Nano、骁龙8 Elite/Gen 5手机推理；AndroidWorld在控制主机模拟器，时延含通信。 |

**例子。** 一个助手连续执行同类查询，工具定义和部分上下文保持不变，输出也包含重复结构。可以复用前缀KV，以已有token片段作草稿，再让目标模型验证；若下一步环境变化可预测，还可以在当前操作等待期间准备下一步计算。只有观察到的新状态与预测一致，提前准备的状态才应被采用。

```text
稳定输入 → 前缀复用；重复输出 → 提议＋目标验证；可预测下一状态 → 提前计算＋到达后校验
                    缺少匹配、状态变化或收益不足 → 退回正常推理
```

**对我们意味着什么。** 这比“给DSpark做一次领域微调”提供了更多可比较的路径：无模型草稿、能力与轨迹条件化的片段提议、状态变化后的缓存失效、按真实收益启停推测。PastForward与我们的设备范围尤其接近，但它面向GUI、使用2B VLM，并有控制主机模拟器；我们若做文字MCP Agent，必须证明方法在更短输出、更小目标模型和新家庭状态下仍值得用。已有这些论文后，也不能笼统宣称“首次利用工具结构加速端侧Agent”。

## 3. 动作专家与反馈训练：让较小模型学到“为什么这一步有效”

这一组包含两个相互联系的思路。其一是将定位、选择、参数等局部能力交给合适的小模型；其二是改变监督信息，让训练看到动作后的证据、学生自己的偏航状态或逐步骤师生差异。它们增加的研究变量是能力边界与训练信号，超出将现成轨迹统一做SFT。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P08 · [GoClick: Lightweight Element Grounding Model for Autonomous GUI Interaction](https://arxiv.org/abs/2604.23941)；首发字段：2026-04-27 · [PDF](https://arxiv.org/pdf/2604.23941) | 用230M encoder-decoder模型专做文字到界面元素定位，结合渐进数据筛选；把局部技能从通用大模型中拆出来。 | GUI grounding与端云协作定位模块证据；小模型不代表完整Agent也只有230M，不能直接推出手机全链路性能。 |
| P09 · [The Next Screenshot Knows: Gated Hindsight Distillation for Mobile GUI Agents](https://arxiv.org/abs/2608.06065)；首发字段：2026-08-06 · [PDF](https://arxiv.org/pdf/2608.06065) | GHD让训练期教师额外看到动作后的截图，重评分学生响应；仅学生失败且后见教师恢复示范动作时施加相应蒸馏。 | AndroidWorld/AndroidLab的训练方法研究；部署学生不看未来截图。本轮未核到手机全链路速度收益。 |
| P10 · [SOD: Step-wise On-policy Distillation for Small Language Model Agents](https://arxiv.org/abs/2605.07725v3)；首发字段：2026-05-08；本轮v3 · [PDF](https://arxiv.org/pdf/2605.07725v3) | 学生先执行自己的工具轨迹，再按步骤师生偏离调整蒸馏权重，并结合结果奖励，缓解错误工具调用引起的状态漂移。 | 包含0.6B与1.7B学生；数理、科学、代码工具任务，尚不能作为手机或家居部署结论。 |
| P11 · [Skill-Guided Continuation Distillation for GUI Agents](https://arxiv.org/abs/2606.18890)；首发字段：2026-06-17 · [PDF](https://arxiv.org/pdf/2606.18890) | SGCD先让无Skill辅助的学生走几步，到达真实偏航状态，再由Skill指导策略续做，收集成功后续与专家轨迹混合训练。 | OSWorld-Verified，8B/10B/30B级等后训练设置；可借鉴偏航状态监督，未验证0.6B端侧迁移。 |

**例子。** 菜单打开前，学生不知道正确选项在哪个菜单里；下一张截图揭示了动作后果。GHD允许教师在训练时利用这份额外证据指导学生，部署学生仍只看当时可见信息。SGCD则先让学生自己走到一个不理想状态，再学习如何续做，减少只学“从正确起点一路成功”的局限。

```text
普通模仿：专家成功前缀 → 下一动作
反馈训练：学生实际状态＋训练期后果／指导 → 可学习的动作监督 → 部署时仅使用当前信息
```

**对我们意味着什么。** 我们的虚拟环境可以提供动作前后状态和可验证目标，适合研究“后果感知的学生纠错训练”。例如，教师额外知道一次动作为什么未生效，并将这种信息转成学生当前能执行的下一步；但部署输入不能包含未来结果或隐藏答案。若沿此方向做，需要与普通SFT、同等数据量的学生纠错SFT及相应蒸馏基线比较，才能说明改进来自新训练机制，而非只是多用了合成样本。GoClick还提醒我们，小规模下encoder-decoder等结构选择应按局部任务验证，不能默认完整生成模型最适合每项判断。

## 4. 异步与按需验证：把“等待”变成可以安排工作的时间

这一组重点改变执行时间线。用户还在补充输入、工具正在等待回执、环境在持续变化时，系统未必需要完全串行停住。可以并行做不产生副作用的准备，或者让低成本观察器维持状态，只在不确定、偏离或必要时调用较贵的推理／验证模型。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P12 · [Speculative Interaction Agents: Building Real-Time Agents with Asynchronous I/O and Speculative Tool Calling](https://arxiv.org/abs/2605.13360v2)；首发字段：2026-05-13；本轮v2 · [PDF](https://arxiv.org/pdf/2605.13360v2) | 让推理、流式用户输入和工具响应异步重叠；以时钟式序列与合成数据训练3B模型处理迟到信息和试探调用。 | 含云模型与3B开源模型，部分语音到达和TinyAgent工具延迟为模拟；不是手机真实流式系统的统一实测。 |
| P13 · [MobileExplorer: Accelerating On-Device Inference for Mobile GUI Agents via Online Exploration](https://arxiv.org/abs/2605.26546)；首发字段：2026-05-26 · [PDF](https://arxiv.org/pdf/2605.26546) | 在VLM推理期间并行探索相关UI，保存提示信息，以双层回退恢复界面，减少后续推理步骤。 | Galaxy S24、Jetson AGX Orin、M4设备推理；主要基准为主机模拟器，另有物理手机案例；不能假设所有探测动作可逆。 |
| P14 · [ProcAgent: An Agentic Framework for Procedural Task Guidance on Edge with Human-in-the-Loop](https://arxiv.org/abs/2607.24770)；首发字段：2026-06-09 · [PDF](https://arxiv.org/pdf/2607.24770) | 低成本持续感知提出进度，符号任务图维护状态，模糊或偏离时才触发视觉验证，另配交互Agent与用户确认。 | 单台Jetson AGX Orin 64GB全本地；CLIP proposer、3B视觉验证、20B交互模型，文本约2秒/视觉约8秒，非0.6B方案。 |
| P15 · [Harmonizing Real-Time Constraints and Long-Horizon Reasoning: An Asynchronous Agentic Framework for Dynamic Scheduling](https://arxiv.org/abs/2605.29262)；首发字段：2026-05-28 · [PDF](https://arxiv.org/pdf/2605.29262) | RACE-Sched以快速符号启发式执行调度，LLM在并行慢流中提出并沙盒验证规则，经原子更新交给快流。 | 工业动态作业调度基准；支持快执行/慢推理分离的机制，不是手机Agent硬件证明。 |

**例子。** 在装配辅助中，便宜的感知模块持续判断当前步骤，只有“可能已完成”或“疑似做错”时才请求VLM验证；交互模型不需要每个视频帧都参与。对流式用户输入，可以先准备检索，等条件完整后再决定最终动作。但“先准备一个候选结果”与“先替用户执行不可撤销操作”是两件事，论文中的回退或验证机制不能省略。

```text
轻量观察／外部操作持续运行 ────────────→ 状态事件
            │                            │
            └→ 后台准备、推理或验证 ←─────┘
                        ↓
                 证据满足后采用结果
```

**对我们意味着什么。** 这提供了一个比单纯FAST／DEEP更宽的设计轴：哪些工作应一直便宜地做、哪些工作应事件触发、哪些工作可以在设备回执期间提前准备。ProcAgent已有Jetson全本地与交互研究，但用的模型比我们的目标重得多；RACE-Sched的快执行慢推理分离也不要求我们转向通用自动演化。可以先在固定任务范围做异步准备与状态验证，比较少了多少串行等待，以及错误预判浪费了多少计算。

## 5. 主动Agent与学习型触发器：先决定“现在是否需要LLM”

这条方向比“收到指令后选快慢档”更进一步：系统持续接收事件，却不应该对每个事件都调用语言模型。新的研究对象是何时干预、关联哪些对象、需要何种上下文，以及用户是否希望此时被打扰。模型的沉默也成为一种可评价的输出。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P16 · [Do Proactive Agents Need an LLM to Decide When to Act?](https://arxiv.org/abs/2605.30152v2)；首发字段：2026-05-28；本轮v2 · [PDF](https://arxiv.org/pdf/2605.30152v2) | 把活动视为事件—实体图，TGL一次前向输出触发概率与上下文实体分数，仅触发时才调用语言Agent。 | M3 Pro笔记本约13.99ms/事件；含109M冻结BGE与1.16M可训练参数，约220MiB常驻，不是只有一个小MLP。 |
| P17 · [Deep Personalization: Continuous Context Observation for Local Proactive Agents](https://arxiv.org/abs/2611.13457)；首发字段：2026-11-10 · [PDF](https://arxiv.org/pdf/2611.13457) | Coco的Observer持续观察、保留紧凑用户上下文，从接受/忽略等反馈学习干预；变化感知去帧与优先调度降低观察成本。 | 本地Observer部署在RTX 5090或DGX Spark，用9B或35B-A3B等；有一周用户研究，不能理解为手机全Agent0.6B。 |
| P18 · [ProactiveMobile: A Comprehensive Benchmark for Boosting Proactive Intelligence on Mobile Devices](https://arxiv.org/abs/2602.21858v4)；首发字段：2026-02-25；本轮v4 · [PDF](https://arxiv.org/pdf/2602.21858v4) | 把主动帮助定义为从设备上下文推断潜在需求并生成可执行API序列，包含多答案标注，区别于只执行显式命令。 | 63个API、14种情境、3,660余实例；包含7B微调基线，属于移动任务能力评测，不是手机推理时延证明。 |
| P19 · [Affective Agent: On-Device Personalized Intervention Reasoning for Wearable Systems](https://arxiv.org/abs/2609.12322)；首发字段：2026-09-11 · [PDF](https://arxiv.org/pdf/2609.12322) | 以感知、个性化记忆与小模型推理三层决定干预、等待或弃权，用结构化记忆适应用户而非每人重训。 | 0.5B/0.6B、Raspberry Pi CM5部署可行性；决策数据为合成纵向情境，时间只含模型推理，排除传感与主机流程。 |

**例子。** 系统观察到文档、日历和窗口活动变化，可以先由小型事件模型判断是否值得建议帮助，并给出相关实体；只有触发时，语言Agent才组织建议。TGL原工作对事件和实体图建模，输入不是一条孤立用户命令。因此，它能启发我们研究轻量触发，但不能直接当成“文字FAST／DEEP二分类已经解决”的证据。

```text
连续活动／设备事件 → 轻量触发＋关联对象选择 → 不触发则结束；触发才调用语言Agent
                                                     ↓
                                           用户反馈更新个性化
```

**对我们意味着什么。** 如果希望研究更主动的家居助手，可把设备状态、用户活动与偏好组织成事件状态，研究何时询问、建议或启动已授权过程。不过这会增加数据、用户反馈和干扰成本的评测要求，属于可以独立选择的扩展方向，不能无成本塞进现有命令控制论文。Coco与TGL分别给出“较强本地Observer”和“较轻的触发控制器”两端方案，适合比较怎样将后台成本压低。

## 6. 预算记忆：让Agent在有限资源里积累经验，同时知道该忘什么

记忆在这些工作中不只是给模型多一个RAG工具。它是持续变化、占用容量并影响以后任务的系统状态。端侧尤其需要区分有用经验、暂时状态、过时结论和个人偏好，并测量维护、检索和带入上下文的成本。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P20 · [Forget to Improve: On-Device LLM-Agent Continual Learning via Budget-Curated Memory](https://arxiv.org/abs/2606.25115)；首发字段：2026-06-23 · [PDF](https://arxiv.org/pdf/2606.25115) | CURATOR按每字节净价值决定保留、分享与信任经验，丢弃冗余、过时或有害条目；主规划模型保持冻结。 | 真实Jetson AGX Orin/Thor、3B/7B规划器及机械臂测试；改的是经验存储治理，不是运动控制策略。 |
| P21 · [MemArena: An Ego-Centric Benchmark for On-Device Agentic Personal Memory Assistants at Scale](https://arxiv.org/abs/2608.02613v2)；首发字段：2026-05-20；本轮v2 · [PDF](https://arxiv.org/pdf/2608.02613v2) | 在同一多会话世界中构造自我视角历史，比较记忆后端、阅读模型与权限行为；避免只测孤立问答的记忆。 | Spark GB10本地测量与合成长期历史；按10月v2判读，旧摘要的0.6B结果不能混作当前主结果。 |
| P22 · [Me-Agent: A Personalized Mobile Agent with Two-Level User Habit Learning for Enhanced Interaction](https://arxiv.org/abs/2601.20162)；首发字段：2026-01-28 · [PDF](https://arxiv.org/pdf/2601.20162) | 个人奖励模型辅助偏好学习，长期与应用级分层记忆解释含糊请求；通过User FingerTip等任务测个性化。 | 较早的2026背景工作；本轮核到移动任务/记忆方法，未核到完整手机小模型时延结果。 |

**例子。** 某次失败经验“这个入口打不开”可能只对旧版本应用或一次离线状态有效；永久保留并反复检索反而降低未来成功率。预算记忆可以保存适用条件、有效期和来源，再按长期净收益决定保留或替换。CURATOR的真实Jetson证据很有参考价值，但它改变经验存储，不是让主模型通过权重训练获得了持续学习能力。

```text
成功／失败经历 → 提炼带条件的经验 → 价值、时效与容量检查 → 保留／更新／遗忘
                                                  ↓
                                            后续按需检索
```

**对我们意味着什么。** 可研究跨天使用中新设备、新偏好或环境变化后，旧经验怎样失效，以及小模型能否用少量高价值经验减少查错与重试。需要同时测连续任务质量、查询成本、上下文长度和错误记忆的传播。相比每条命令独立测试，这会引入新的研究维度；但要有长期任务流，不能只用一次性问答成绩支撑“长期适应”。

## 7. 设备进入设计循环：模型、量化与引擎一起接受实机反馈

这组研究并非全是“部署一个用户Agent”。Mobile AI Factory构建手机专用模型，EngineAgent让开发Agent适配推理引擎，TierKV和MixMoMo则解决具体底层瓶颈。它们共同提示：参数量、量化标记和理论算力不足以决定某个Agent配置是否合适，真实设备与导出产物应进入选择过程。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P23 · [Mobile AI Factory: Building Specialized Language Models for Your Mobile Device](https://arxiv.org/abs/2611.13509)；首发字段：2026-11-10 · [PDF](https://arxiv.org/pdf/2611.13509) | 将目标手机的实测画像用于模型、量化、引擎和后端选择，再通过数据/微调搜索得到任务专用部署产物。 | 四台Android、十类任务；训练搜索在服务器，部署配置由手机测量约束，并非手机上训练或完整Agent评测。 |
| P24 · [EngineAgent: Agentizing On-Device LLM Inference Engines with Inference Stack Hierarchy Awareness and Hardware Abilities](https://arxiv.org/abs/2611.14356)；首发字段：2026-11-10 · [PDF](https://arxiv.org/pdf/2611.14356) | 建立引擎层级与硬件知识，builder修改转换、图与算子，auditor通过真设备编译执行及logit对齐推动修复。 | 12项模型适配任务、CPU/GPU/NPU四类引擎后端组合；是用Agent开发端侧引擎，不是日常用户Agent部署。 |
| P25 · [TierKV: Long-Context On-Device LLMs via Predictive Multi-Tier KV Caching](https://arxiv.org/abs/2609.21172v2)；首发字段：2026-09-18；本轮v2 · [PDF](https://arxiv.org/pdf/2609.21172v2) | 从prefill表示预测缓存需求，在准确、低秩与闪存层之间分配token和秩，联合内存与质量预算。 | 三个移动SoC的推理系统证据；属于支撑Agent的长上下文基础设施，不是完整智能体方法。 |
| P26 · [MixMoMo: Accelerating Extra--Large MoE Inference with Mixed--Precision GPU--NPU Execution on Mobile Devices](https://arxiv.org/abs/2611.33981)；首发字段：2026-11-25 · [PDF](https://arxiv.org/pdf/2611.33981) | 联合专家量化敏感性与运行时风险决定精度，再安排GPU/NPU专家执行和高效反量化。 | 两种移动平台、三种MoE模型；适用于MoE，不能把专家调度或加速倍数直接套到稠密0.6B。 |

**例子。** 同一个0.6B模型在两台手机上可能具有不同的最佳CPU／GPU后端，导出成另一种量化格式还可能改变参数生成质量。可以先测每种候选配置，再根据任务输入输出分布筛选；发现某个算子或模型结构未支持时，EngineAgent研究的是怎样借设备端验证帮助开发适配，而非用一句模型能力说明解决引擎问题。

```text
任务分布＋候选模型／量化／引擎 → 目标设备运行与质量检查 → 可行配置 → 训练或部署调整
```

**对我们意味着什么。** 我们已有手机GPU／NPU与DSpark记录，适合继续做任务驱动的后端选择，并把训练后的模型重新放回目标引擎评测。若要研究新方法，应选清楚一个瓶颈：长上下文缓存、结构生成、草稿开销或特定后端适配。将这些全部纳入一个优化器，可能扩大工程范围而分散问题。尤其MixMoMo的MoE专家设计不宜直接作为稠密0.6B模型的方法来源。

## 8. 执行治理：把“模型提出动作”与“设备允许生效”分开研究

这组把执行边界作为研究对象，方法差异也很大：可以用小模型学习干预窗口，可以用明确的动作记录与验证路径管理执行，也可以离线编译权限和状态检查。它们说明，减少错误动作不必只依靠主模型更长的思考，但边界模块也需要质量与成本评测。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P27 · [MobileGrail: Learning Compact Guardrails for On-Device deployable Mobile GUI Agent Safety](https://arxiv.org/abs/2611.29847)；首发字段：2026-11-23 · [PDF](https://arxiv.org/pdf/2611.29847) | 2B级护栏维护循环任务状态，区分unsafe动作和可提前block的干预窗口，用有后端验证的环境训练干预时机。 | Q4在骁龙8 Elite的中位护栏推理约4.7秒；有本地证据，但不能因此认为适合每个3秒控制请求。 |
| P28 · [MATE: Mobile Agent Trustworthy Execution for Safe and Efficient Mobile Control](https://arxiv.org/abs/2611.25526)；首发字段：2026-11-19 · [PDF](https://arxiv.org/pdf/2611.25526) | 将候选UI动作变成结构记录，运行时允许/阻止/申请确认；重复请求走验证过的预定义路径，再检查执行后屏幕。 | 移动执行层与AndroidWorld/MobileSafetyBench；示例使用GPT-4o，不能视为模型也在本地。重复路径覆盖范围需单列。 |
| P29 · [Auto-Policy, not Auto-Skill: Compiled Agent Skills for the Physical World](https://arxiv.org/abs/2608.25091v2)；首发字段：2026-08-25；本轮v2 · [PDF](https://arxiv.org/pdf/2608.25091v2) | Edge Skillguard将调用权限、租约、状态与传感新鲜度编译成确定性检查，和Skill共同版本化，减少运行时模型判定。 | 按11月21日v2：真实edge控制平面检查约1ms；这是准入判断时间，不是LLM或物理任务总时间。 |

**例子。** “给某人发送信息”可能包含读取联系人、选对象、组织内容和最终发送。读取阶段可正常进行，执行前则要确认对象与授权状态。一个护栏若每次都重读完整历史，既慢又可能过早阻止正常操作；有状态检查器可以保留必要证据，再判断何时必须介入。对于规则足够明确的权限边界，编译式检查可以避免再次调用LLM，但它也不能解决所有自然语言理解问题。

```text
Agent候选动作＋任务进度＋有效授权证据 → 状态化检查 → 允许／补充确认／阻止 → 结果回读
```

**对我们意味着什么。** 家居执行器可以检查能力、参数、状态与授权条件，同时让小模型负责开放语言理解和组合。若将其作为研究方向，应有具体的错误类型和真实任务需求，而不能只泛谈安全。MobileGrail的本地约4.7秒尤其提醒我们：一个有效的额外模型，仍可能超出即时控制预算；Edge Skillguard的约1ms则只是确定性准入模块，二者不能按数字直接比较高下。

## 9. 六篇拓展参照：端云、资源竞争、观点与评测口径

这些工作不再额外算作第九个核心概念。前四篇用于理解资源与控制权如何分配，P34提供总体观点，P35帮助识别“标题提到端侧”与“实际证明端侧”的距离。保留它们有助于全面判断，但不因此改变我们的纯本地目标。

| 编号、论文与日期 | 原工作的关键机制 | 实际部署与证据边界 |
|---|---|---|
| P30 · [EdgeWise: Bringing Long-Horizon Agents to the Edge via Selective Cloud Delegation](https://arxiv.org/abs/2610.17560v2)；首发字段：2026-10-13；本轮v2 · [PDF](https://arxiv.org/pdf/2610.17560v2) | 端侧SLM主导长任务，以逐步骤RL学习何时求助云端，不额外增加在线判别模型。 | 代码/终端任务与本地工作站部署；主要是能力—调用成本取舍，不能声称手机本地decode加快。 |
| P31 · [Empowering Edge Agents: A Systematic Analysis of Edge-Cloud Collaboration in LLM Agent Execution](https://arxiv.org/abs/2610.17816v2)；首发字段：2026-10-13；本轮v2 · [PDF](https://arxiv.org/pdf/2610.17816v2) | EC2-Bench评估长轨迹中的云参与位置、资源与隐私；发现边端能力变强后，协作控制权可更多留在边端。 | 可执行数字工作空间与协作架构研究；本轮未核到手机端0.6B全链路实验。 |
| P32 · [Coordinated Networking for On-Device Agent-Augmented Real-Time Communication](https://arxiv.org/abs/2607.22854v2)；首发字段：2026-07-24；本轮v2 · [PDF](https://arxiv.org/pdf/2607.22854v2) | 联合调度人类视频流与Agent上下文流，按应用需求控制竞争流速，减少资源竞争造成的响应等待。 | WebRTC与llama.cpp原型；收益来自网络/应用协调，不是推理算子自动加速。 |
| P33 · [AgBench: Agentic AI Benchmarks for Personal AI Devices](https://arxiv.org/abs/2609.38652)；首发字段：2026-09-29 · [PDF](https://arxiv.org/pdf/2609.38652) | 统一比较本地、云端、两类混合Agent与并发负载下的任务成功、延时、成本和数据暴露。 | RTX 5090与Ryzen AI Max+ 395、27B级本地模型；个人电脑级系统，非手机。 |
| P34 · [Beyond Scaling: Agents Are Heading to the Edge](https://arxiv.org/abs/2605.18535)；首发字段：2026-05-18 · [PDF](https://arxiv.org/pdf/2605.18535) | 讨论本地上下文、执行控制和交互反馈为何推动Agent向端侧迁移，提出可检验预测。 | 观点论文；不能把其中的架构主张或低延时愿景当作已测系统效果。 |
| P35 · [Beyond Fluent Generation: A CPU Reliability Benchmark for MCP-Style Tool Calling in Sub-2B Small Language Models for Edge Deployment](https://arxiv.org/abs/2609.07370)；首发字段：2026-09-07 · [PDF](https://arxiv.org/pdf/2609.07370) | 比较小模型调用的格式、工具名及参数，另行检查原始JSON与补救解析结果，展示评测口径会改变可靠性判断。 | 通用CPU、100提示；未实测标题动机提到的各开发板，也不是完整MCP闭环。作为证据反例，不作领先方法。 |

端云协作可以提高完整任务能力或降低强模型调用成本，网络协调可以减少传输竞争；它们都不能自动证明端侧同一模型的prefill或decode变快。观点论文的“应该向端侧发展”也需要由具体设备、任务和成本结果兑现。P35的通用CPU实验则表明，解析修复后的高分可能与原始输出可执行性差很大，因此我们的评测应同时检查原始结构、语义和执行结果。

## 10. 从这些工作里，哪些更值得我们做出一个具体的新机制

当前最值得优先验证的，是“可验证经验提议”“反馈驱动的小策略训练”“事件触发与异步执行”三条路线。它们不是已证实的新颖贡献；下面列的是相对我们已有“SFT＋两档配置＋推理加速”更具体的候选研究问题。每条都要与相应已有方法对照，不能把换场景直接当作领先证据。

| 候选问题 | 可以尝试的具体机制 | 与已有工作的区分需要靠什么证明 | 最小先导实验与停止信号 |
|---|---|---|---|
| R1．已有经验能否减少0.6B的实际生成，同时适应新设备与新状态？ | 依据能力契约和状态版本提取可复用输出片段，以当前模型验证；不满足条件时退回生成。可比较n-gram、历史提议与领域DSpark | Agent-X已做无模型草稿，PastForward已做经验计算复用；我们需证明能力条件化、失效管理及更小文字Agent的收益，不能只复现查表 | 同一组真实输出在冷启动、经验积累、设备／状态变化下测完整成本；若验证与维护开销抵消收益，或只对重复实例有效，就不宜做核心 |
| R2．能否把执行后果转成0.6B可学习的恢复能力，部署时不增加重型辅助？ | 教师在训练期利用动作后状态或错误原因重评分；从学生实际偏航状态收集可执行后续，训练部署时只看当前证据的策略 | GHD、SGCD与SOD已有相邻机制；需证明对工具状态、约束组合和跨环境迁移的新处理，而非笼统声称“反馈训练” | 固定数据与计算预算比较普通SFT、纠错SFT及候选方法；在保留设备／家庭与手机上测成功和重试。若同量纠错SFT已达到同等效果，应收缩主张 |
| R3．能否用低成本状态更新和验证，减少进入串行LLM路径的次数？ | 轻量事件模块维护状态；明确时直接继续，出现歧义才补查或升级；等待回执时做可丢弃的准备计算 | ProcAgent已有按需验证，TGL已有学习触发，MobileExplorer已有并行探索；我们需验证适合工具型小模型的触发信号、动作依赖与失效恢复 | 比较串行固定流程、规则触发和学习触发，计入错误触发、遗漏和无效提前计算；若复杂度只转移到大量手写规则且难迁移，就不宜继续扩张 |

R1最接近已有加速积累，也最容易用冻结模型比较净成本；R2最接近数据与训练基础，适合检验“小模型不仅快，而且能处理多种反馈”；R3提供较新的运行时间线，但需要先限定事件与动作范围。若选择主动帮助，则应把第5组单独升级成任务定义与用户研究，不建议同时把主动性、长记忆、异步和护栏全部纳入首篇论文。

这三条也不要求立即研究自动Harness协同演化。可以固定总体运行结构，在某个明确的提议、监督或触发机制上做出改进。先用小规模受控实验排除没有净收益的方案，再据结果确定论文的切入点。

## 11. 建议优先读的八篇与阅读目的

| 顺序 | 论文 | 先读什么问题 |
|---|---|---|
| 1 | [PastForward](https://arxiv.org/abs/2609.32166) | 历史经验如何变成可验证计算；哪些状态才能复用；手机与Jetson如何测 |
| 2 | [Agent-X](https://arxiv.org/abs/2605.10380) | 为什么无模型草稿和前缀组织可能比额外草稿LLM更划算 |
| 3 | [MobiInfer](https://arxiv.org/abs/2611.08496) | 同时优化prefill与decode时，哪些部分精确、哪些部分近似 |
| 4 | [GHD](https://arxiv.org/abs/2608.06065) | 未来结果如何只在训练阶段提供有效监督，部署不泄露未来信息 |
| 5 | [SGCD](https://arxiv.org/abs/2606.18890) | 为什么学生实际偏航状态比单纯增加专家成功轨迹更值得处理 |
| 6 | [ProcAgent](https://arxiv.org/abs/2607.24770) | 快感知、按需验证和交互Agent怎样在真实Jetson上配合 |
| 7 | [TGL触发器](https://arxiv.org/abs/2605.30152v2) | 哪些持续判断可由小型结构模型承担；外部编码器成本是否也算入 |
| 8 | [Coco / Deep Personalization](https://arxiv.org/abs/2611.13457) | 主动Agent的真实连续负载、个性化反馈和本地观察成本是什么 |

若首先希望回答“我们能否做得更新”，接下来适合从这八篇里选择一条机制链深入复现。是否能够领先，要看新的机制能否在已有强基线、真实目标设备和未见任务条件下留下稳定收益；这份调研提供候选方向与对照来源，后续需要以实验确定取舍。

