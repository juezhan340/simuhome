# 智能家居与通用端侧 Agent：自适应推理、工具配置与 Harness 调研

最后修改：2026-11-25 23:10（Asia/Shanghai）

本文服务于当前研究方向：用同一个轻量端侧模型处理即时家居控制与自动化规则编写，根据请求选择 non-thinking、有限 thinking、检索和工具配置，再通过领域数据、SFT／RL 与推理优化提高实际可用性。研究对象分为“智能家居直接相关研究”和“通用端侧 AI／Agent 研究”；来源分为本地论文与源码、互联网一手资料。本文是调研与方案比较，不代表已经选定实现或完成手机实验。

逐篇介绍统一说明“问题—主要方案及其配合关系”，保留各文献的证据边界。联网新增论文的主页与PDF下载入口另见[07_联网补充论文清单与下载链接](<07_联网补充论文清单与下载链接.md>)。

## 1. 核心问题与调研范围

### 1.1 先回答：是否必须专门训练一个分类器？

**不必须。已有系统采用了多种实现：规则判定、复用主模型进行短分类、独立训练小分类器、从主模型 hidden state 预测预算、让主模型经后训练自行选择模式，以及生成后按验证结果升级处理。** Harness 负责执行选择结果、组装对应上下文和工具、控制预算与保存轨迹；选择器只是其中一个组件。[H01]、[H02]、[H03]、[H04]、[G01]、[G02]、[G03]、[G04]

```text
请求进入 Harness
    ↓
选择本次处理配置：可由规则、提示式分类器、训练式选择器或主模型完成
    ↓
组装系统提示、家庭上下文、检索材料、工具集合和生成预算
    ↓
同一个主模型生成动作、规则、澄清或拒绝
    ↓
确定性校验 → 必要时有限修复 → 执行或提交规则 → 返回可核对结果
```

以下关系应在阅读论文时保持分开：

| 容易混淆的说法 | 本文采用的准确含义 |
|---|---|
| “有 classifier” | 可能只是一个输出类别标签的 LLM prompt，未必有独立分类模型 |
| “没有独立分类器” | 仍可能训练过主模型，或需要额外一次 LLM 调用 |
| “免训练” | 通常指没有新增训练；阈值、提示、候选集及其校准仍需设计 |
| “同一模型” | 可以复用同一套权重，采用不同请求配置；不等于同一次生成完成全部工作 |
| “端侧／local” | 可能指服务器本地、树莓派、Jetson 或手机，必须核对硬件 |
| “快模型／fast 变体” | 可能是另一套适配后权重，不能自动等同于同一 checkpoint 切换 thinking |
| “支持 reasoning 参数” | 只说明框架能传配置，不能证明已经实现自动推理预算策略 |

### 1.2 本地实际目录与阅读层次

2026-11-25 实际扫描到 **5 个子目录、44 个 PDF 和44个 TXT**。这些是文件数，包含中英文副本和跨目录重复，不作为独立论文篇数。本次按磁盘上的实际五组全部筛查。

以上为本轮调研开始时的库快照。随后已将07中的16篇联网论文收入`1125_自适应推理与端侧Agent相关的论文`，新增16份PDF和16份TXT；原五组文件不变，下载与本地入口见[07清单](<07_联网补充论文清单与下载链接.md>)。

| 本地子目录 | PDF / TXT | 本次主要用途 |
|---|---:|---|
| `0520_方法相关的论文` | 20 / 20 | AdaHome、MiCU、IoTGPT、DS-IA、HomeFlow 等方法 |
| `0524_4个bench` | 5 / 5 | 任务分类、直接推理与工具交互、thinking 对照 |
| `1111_端侧相关的论文` | 4 / 4 | VCU-LLM、CIDER、LocalIntent、On-Device LLMs |
| `1111_规则相关的论文` | 8 / 8 | HomeGenii 与规则创建、修改、验证 |
| `1111_其他相关的论文` | 7 / 7 | EchoLIFE 的按需调用、TSGen 的领域数据与系统组织 |

阅读顺序是目录与 README → 全库相关关键词筛选 → 高关联正文的设计、训练与评估章节。TXT 中存在控制字符，部分检索使用文本模式，避免把有 NUL 字节的文本当成二进制跳过。没有声称逐字读完全部44份全文。

本次重点比较12项家居相关工作、15项通用方法研究，并补充1份目标模型卡、3个本地 Harness 代码快照和2份官方工作流资料。通用研究允许纳入服务器上的方法，因为用户需要的是可借鉴的 AI 主线；其硬件适用边界单独标注。

### 1.3 证据口径

| 标记 | 含义 | 能支持的结论 |
|---|---|---|
| L-正文 | 已检查本地论文相关正文 | 论文实际写了什么；不能证明当前代码和线上服务状态 |
| L-索引 | 本地 README、综述或任务整理 | 筛选阅读入口；精确机制应回到正文 |
| W-正文 | 联网阅读论文 HTML、PDF 或官方技术正文 | 当前可访问版本的机制与实验设置 |
| W-摘要 | 官方摘要、出版页或作者项目页 | 研究目标和主要方法；未展开的实现细节不作推断 |
| C-源码 | 本地冻结提交的指定调用链 | 该快照怎样实现；不能外推整个框架从来没有某功能 |
| 本文判断 | 综合证据形成的设计建议 | 有依据的候选路线，仍需要本项目实验 |

互联网优先采用 ACM／IEEE、ACL Anthology、NeurIPS／PMLR、arXiv、作者项目页和官方仓库。聚合站和自动论文评价仅用于发现线索，不作为机制与性能结论的证据。部分 ACM 页面抓取受限时，使用本地全文，并在索引中说明；未把本地文件名直接当成已核实的发表信息。

## 2. 第一类：智能家居直接相关研究

### 2.1 机制总表

| 工作 | 实际切换什么 | 谁作选择，是否另训分类器 | 对当前 Harness 的价值 |
|---|---|---|---|
| AdaHome [H01] | 直接规划／短草稿推理；模糊请求增加确认 | **结构化 LLM prompt 输出类别，无独立分类器训练** | 最直接的按请求选择推理流程案例 |
| VCU-LLM [H02] | 不需要设备信息／需要服务／需要服务与状态；相关设备筛选 | **预训练句子编码器＋训练的两层全连接分类器** | 提供可复现的小分类器与端侧开销证据 |
| CIDER [H03] | 五种请求类别对应不同解析与知识查询路径 | **sLLM 填结构化模板＋确定性类别映射** | 分类可以与语义解析共同完成 |
| LocalIntent [H04] | 普通请求／持久规则，随后使用对应 schema 与校验 | **一次本地 LLM 路由＋一次分支生成**；标签异常时用时间线索启发式 | 与即时控制／规则编写的划分最接近 |
| HomeGenii [H05] | 将查询分配到规则簇，再检索示例和上下文 | **BERT 表示＋训练的分类层** | 是检索路由；不能当作 thinking 开关的直接证据 |
| EchoLIFE [H06] | 默认规则执行／低确定性时 LLM 复核与历史检索 | **规则候选分数差阈值**，没有为这一门控另训神经分类器 | 便宜路径与深入路径可以由简单可解释信号连接 |
| MiCU [H07] | 基础领域模型与压缩设备规格的 fast 变体 | 有领域训练及压缩适配；**未在所查部分找到逐请求自动切换策略** | 参考课程学习、SFT＋RL及输入压缩 |
| IoTGPT [H08] | 复用已有子任务知识／重新分解与翻译 | 分层任务记忆和复用；本文不将其称为训练式快慢分类器 | “已有有效经验”也可以减少模型工作量 |
| DS-IA [H09] | 执行、拒绝、澄清及混合请求过滤 | LLM 意图分析＋确定性房间／设备／能力检查 | 提供交互分流和执行校验边界 |
| SMH-Bench [H10] | 对照直接推理／工具交互，以及 thinking／non-thinking | **评测配置对照，无自动路由器结论** | 提供任务级收益差异与模式误选等错误分类 |
| HomeFlow [H11] | 合成可验证交互轨迹并训练 agent | 环境反馈、SFT和逐步 RL；所查材料不支持其已有任务时限路由器 | 是领域轨迹与训练闭环的参考 |
| Trail [H12] | 由运行时注册表提供候选，分层选择房间、设备、操作和参数 | **微调 selector，置信度校准后可放弃** | 另一种压低开放式生成负担的控制架构 |

### 2.2 请求理解与本地控制：怎样兼顾能力和开销

**AdaHome** [H01]｜问题：统一使用复杂推理会拖慢简单控制，而模糊意图和长期偏好又难以靠固定命令覆盖。

方案：先用结构化LLM提示把请求分为直接、间接和模糊三类；直接请求生成动作，后两类采用Chain-of-Draft短草稿与JSON计划，模糊请求再引入用户确认；同时把偏好存入可检索记忆，以语义相似性和时间衰减支持后续适配，并用结构校验与重试约束输出。几个部分分别处理计算分配、意图不确定性和个性化，组成可持续使用的本地助手。其classifier就是提示式调用，无独立分类器训练；短草稿也不等同于模型原生thinking开关。证据：L-正文＋W-正文，§3及附录A。

**VCU-LLM** [H02]｜问题：端侧小模型理解“太热了”等模糊命令时，需要足够的设备知识，但完整设备描述又造成长输入、幻觉和高时延。

方案：先用冻结的384维句子编码器与两层分类头，判断无需设备信息、需要服务、需要服务及状态，再结合控制因素与设备字典筛选相关信息；用约4万条合成领域样本微调小模型，提高模糊意图到设备动作的映射能力；最后分离静态服务与动态状态，配合固定前缀KV缓存和简短输出降低运行开销。它把“少读什么、怎样学会、怎样跑快”连在一起。分类数据为4,895条；约94.38 ms是整段检索模块耗时，不能写成分类头或手机延迟。证据：L-正文§4—5＋W-出版页。

**CIDER** [H03]｜问题：本地sLLM缺少设备常识、家庭上下文和用户知识，明确动作与开放目标也不能用同一种解析路径处理。

方案：首先构建本体增强知识图谱，把设备、用户、上下文及离线生成的常识组织起来；再让sLLM填结构化模板，由程序映射为目标明确、动作特定、目标驱动、上下文依赖、状态查询五类，进入不同知识查询与意图解析路径；最后结合知识图谱生成和选择设备计划，并处理优先级及冲突。例如“打开这里的灯”需要补位置，“让房间舒服些”需要从目标推导动作。分类与语义解析合并完成，未要求额外训练五分类网络。证据：L-正文§III—IV、算法1＋W-IEEE正文。

**LocalIntent** [H04]｜问题：普通命令、持久规则、澄清和拒绝需要不同输出结构，统一提示容易产生与后端不兼容或凭空补全的结果。

方案：同一个本地模型先用一次调用选择Ordinary／Rule分支；随后按分支提供专用schema、上下文与生成策略，普通分支允许命令、澄清和拒绝，规则分支表达触发条件与动作；最后由确定性程序检查设备能力、参数和规则结构，必要时最多修复一次，并限制修复对原意的改变。它把生成正确性落实到分支契约和后端检查，不依赖独立分类器。代价是路由加生成两次调用；论文测量输出与时延，未提供物理设备执行和并发状态管理实测。证据：L-正文＋W-正文§3—4、§5.6。

### 2.3 自动化与持续感知：检索、复用和复核怎样进入系统

**HomeGenii** [H05]｜问题：普通用户难以完整表达带上下文和复杂条件的增强TAP规则，直接让LLM自由生成容易遗漏逻辑，穷举规则库又难覆盖多样需求。

方案：先以意图分类、设计模式和参数化模板组织规则知识；再按行为与词汇语义形成规则簇，用BERT表示与分类层定位查询所属簇，检索相关规则和上下文；之后通过压缩、迭代生成及结构／实体／服务校验形成规则，并提供用户可理解的表达供反馈修订。例如“晚上没人时关灯”可借助已有模式补足条件结构，而设备实体仍需绑定当前家庭。分类器负责检索去向，不能据此认定其实现了thinking门控。证据：L-正文§5.2—5.5及用户研究，出版页访问受限。

**EchoLIFE** [H06]｜问题：居家活动声学识别面临跨家庭差异和标注不足，若每个片段都调用LLM，持续运行成本又过高。

方案：先结合房间占用与声学片段生成结构化语义摘要，减少原始感知流的处理负担；利用LLM依据家庭布局、用户信息和活动知识生成可执行RuleBook，让日常识别优先走规则；仅当最高两个候选分数之差低于阈值时，才调用LLM，并补充相似历史片段和近期上下文，另以日常更新维护规则。其核心是把昂贵理解转成可复用规则，再对不确定结果按需复核，门控无需另训神经分类器。任务属于活动识别，其阈值不能直接用于命令控制。证据：L-正文§6.2—6.3、§7.6.5。

**IoTGPT** [H08]｜问题：LLM家居控制存在生成不稳定、重复推理带来的高延迟与成本，以及用户偏好难以跨设备复用的问题。

方案：先把复杂请求分解成可校正的子任务，并通过结构化提示与校正机制约束设备指令；再将子任务和对应指令组织成分层任务记忆，让后续请求复用已有知识，减少LLM调用；最后把偏好抽象为与具体设备无关的环境属性，使空调上学到的“凉爽”偏好也能指导其他制冷设备。分解提供复用单位，记忆降低重复工作，偏好层支持个性化迁移。例如“准备睡觉”可复用调灯与调温子任务。复用写动作时仍需重查当前能力和状态；它并非训练式thinking分类器。证据：L-正文摘要、引言及任务复用段落。

**DS-IA** [H09]｜问题：家居Agent可能对不合理请求贸然执行，也可能过度澄清；混合请求中还容易出现虚构设备、能力不匹配和遗漏有效动作。

方案：首先由全局LLM意图分析充当语义防线，区分可执行、需澄清和应拒绝的请求；随后在实际家庭中按房间、设备、能力进行确定性级联验证，把意图绑定到真实可用对象；对于混合请求，再通过生成与过滤保留有效操作，阻断无依据部分。两阶段分别回答“应不应该做”和“当前环境能不能做”，减少把语义理解直接当作执行授权的错误。对本项目的价值是澄清、拒绝与执行接地的组合，所查材料不支持其已有时间预算路由器。证据：L-正文意图与验证章节＋W-摘要。

### 2.4 数据、训练与评测：怎样建立小模型能力和可核验依据

**MiCU** [H07]｜问题：智能家居指令与设备规格多样，通用小模型缺乏领域数据和多步推理能力，完整规格又占用大量输入。

方案：从用户日志及设备知识合成DevCmd领域样本，以教师模型补充训练信号；通过课程学习、CoT监督微调和DAPO强化学习逐步提升指令理解与执行能力；再用特殊token压缩设备规格，结合粗粒度映射与细粒度问答适配形成MiCU-fast，降低输入负担。其逻辑是先补数据与能力，再优化设备知识的表达成本。fast变体经过压缩适配，不能直接写成同一checkpoint关闭thinking；所查部分也未发现逐请求自动快慢切换策略。证据：L-正文训练、Token Compression章节＋作者资料。

**SMH-Bench** [H10]｜问题：仅检查静态API答案难以判断Agent是否理解当前家庭状态，也难揭示复杂任务、工具交互和thinking各自带来的收益。

方案：构建可执行HomeEnv，把设备状态、动作和自动化纳入统一环境；组织7大类、22子类共1,100个任务，覆盖不同复杂度和最多135设备的场景；再以状态与自动化验证器评价实际结果，并对照直接推理／交互式Agent及thinking／non-thinking配置。因此，“每天关灯规则”与“查询设备状态”可以在同一接地框架下比较不同计算配置。它提供任务构造和收益差异证据，本身没有学习按请求自动选配置的路由器；其结果也不能代替0.8B手机实验。证据：L-正文任务与评测章节，尤其§4.3。

**HomeFlow** [H11]｜问题：真实家庭交互数据采集昂贵，纯文本角色扮演又缺少可执行环境与明确成功条件，难以稳定生成可用于Agent训练的轨迹。

方案：用HomeEnv与HomeMaker构造可交互、可扩展的家庭；以Blueprint把任务意图编译为可检查的状态条件，让成功标准落到环境变化；再通过MCTS-Flow搜索并筛选交互轨迹，接入SFT和逐步RLVE训练，形成环境、验证、数据、模型相互促进的闭环。它为“如何合成可靠领域轨迹”提供整体参照，核心价值不限于某一种训练算法。本文依据已有本地整理与联网摘要概括，未在本轮逐字重读全文，也不据此认定其已有响应时限选择器。证据：L-索引及既有任务整理＋W-摘要。

**Trail** [H12]｜问题：让本地模型自由生成设备动作，容易产生无效对象和参数，家庭配置变化也会使固定动作描述失效。

方案：由运行时类型化注册表提供真实候选，把控制分解为房间、设备、操作和参数的分层选择；微调共享selector在各层选择候选，并校准置信度，使不确定时能够放弃；再用类型化记忆保留对话中的已有选择，支持连续指令。其思路是先约束决策空间，再学习可靠选择，从源头减少开放生成负担。它适合参考快速控制路径，论文时延使用RTX A4500，不能外推为手机成绩；按2026 arXiv版本引用，未据模板页脚推定会议。证据：W-正文§5.2、§7.2，本地原库无此论文。

## 3. 第二类：通用端侧 AI 与 Agent 研究

### 3.1 两个方向：学会选择与减少选择开销

```text
选择策略的实现位置
    ├─ Harness 外置选择器：规则、编码器分类器、预算分配器
    ├─ 主模型内部策略：输出模式标记、检索标记、求助动作
    └─ 生成过程／结果驱动：hidden state预测、熵阈值、验证后升级

被选择的对象
    ├─ 同一模型的推理模式与预算
    ├─ 不同检索深度与工具流程
    ├─ 不同模型或端云位置
    └─ 整个程序／Harness配置
```

这些方法可以提供机制参考，但多数在数学、问答、服务器或模型服务环境中验证。本文不把它们统称为“已经在手机上验证的端侧方法”。

### 3.2 机制对照表

| 工作 | 选择对象与粒度 | 独立选择器／训练要求 | 与手机同一模型方案的关系 |
|---|---|---|---|
| AdaptThink [G01] | 每题 Thinking／NoThinking | 主模型通过RL学习；不要求外置分类网络 | 很适合参考模式选择与任务能力共同训练 |
| Thinkless [G02] | 每题短回答／长推理 | 通过控制token、配对预热及DeGRPO训练主模型 | 提供模型内选择的明确实现 |
| Sonata [G03] | 在prefill后分配thinking预算 | 冻结主模型表示上训练轻量adapter预测自一致性 | 避免一次自回归路由，但需要推理引擎暴露表示 |
| Adaptive-RAG [G04] | 无检索／单步／迭代检索 | 另训较小LM分类器，标签来自候选策略结果等 | 外置选择器的训练数据构造很有参考价值 |
| Self-RAG [G05] | 是否检索及生成内容的反思判断 | 生成模型学习reflection tokens；原方案另有离线critic数据流程 | 运行时选择可内化；不能因此称整个训练过程无额外模型 |
| RouteLLM [G06] | 强／弱模型，请求级 | 用偏好数据训练router | 可借鉴效用预测；原任务是模型选择，不是thinking开关 |
| FrugalGPT [G07] | 先便宜模型，评分后决定是否调用后续模型 | 学习回答质量评分及级联策略 | 对应“先试快速生成，再决定升级” |
| GlimpRouter [G08] | 每个推理步骤用小模型还是大模型 | 首token熵阈值，免新增训练 | 低成本探测思想可借鉴；仍依赖两模型及logits |
| Timely Machine [G09] | 墙钟时间内如何推理与使用工具 | 时间反馈＋冷启动SFT＋RL训练agent | 与完整任务耗时最接近；无需另立“任务类别分类器” |
| TAB [G10] | 每轮推理分配多少token | 另训Budgeter策略，论文使用1.7B／4B预算模型 | 非微小分类头；不宜直接加在0.8B手机模型旁 |
| Adaptive-GEPA [G11] | 请求路由、工具、提示和程序流程 | 搜索优化router文本与程序，主模型权重固定 | 接近Harness配置优化，离线搜索与在线成本应分开 |
| Bridging On-Device and Cloud LLMs [G12] | 本地完成或调用云端 | RL使端侧模型内部学会求助 | 说明选择能力可融入后训练；云端路径不符合纯本地主线 |
| HybridFlow [G13] | 子任务级端云调度及并行 | DAG依赖＋动态收益成本模型；本次未核定全部参数如何拟合 | 参考依赖与时间成本；按W-摘要层次使用 |
| SchemaWeaver [G14] | 利用schema减少工具调用解码过程 | 不依赖新增模型训练；不是任务路由器 | 有实际移动SoC证据，可用于执行优化 |
| 小模型推测解码实证 [G15] | 比较草稿、验证等加速路线 | 研究加速成本，不承担请求分类 | 帮助选择适合小主模型的解码机制 |

### 3.3 主模型学习快慢选择，或从已有表示预测预算

**AdaptThink** [G01]｜问题：推理模型对简单题也生成长思维链，统一限制长度又会损害困难题，且训练容易偏向单一模式。

方案：把Thinking／NoThinking选择纳入主模型的强化学习策略，用保持任务性能的约束鼓励不必要时省去思考；同时通过重要性采样平衡两类训练轨迹，避免一种模式缺少有效更新。它把“何时想”和“怎样答”放在同一后训练过程，运行时无需外置分类网络。借鉴到家居时，需要让训练数据同时覆盖简短控制与深入规则编写，并以真实任务成功约束节省计算；原数学等任务结果不能证明0.8B模型的家居能力。证据：W-论文正文／摘要。

**Thinkless** [G02]｜问题：长链推理对所有请求一视同仁，直接用常规强化学习学习快慢切换又容易发生模式坍塌。

方案：先构造同题短回答与长推理配对数据，用`<short>`／`<think>`标记进行预热，让模型具备两种可选行为；再用DeGRPO把模式控制token与后续回答的优化分开，分别改善选择策略和内容质量，减少训练向单一模式倾斜。最终由主模型自行选择，不需要增加独立分类器。其重点是稳定学会计算分配，而非只在API里设置开关；主要实验采用1.5B模型、H100训练，手机端耗时仍需另测。证据：W-正文§3—4及NeurIPS页面。

**Sonata／Adaptive Thinking** [G03]｜问题：题目需要多少思考难以在生成前判断，在线采样多条推理路径再估计难度本身又很昂贵。

方案：离线用多条推理结果的自一致性标定思考需求，再训练轻量adapter，从主模型prefill阶段最后层hidden representation预测该信号；推理时据此预先分配thinking预算，并可与已有CoT压缩方法组合。它将昂贵的多路径估计转移到校准阶段，在线复用已经计算的输入表示，省去一次自回归分类调用。该预测头需要训练和引擎内部张量，普通聊天API不能直接接入；量化后稳定性及手机后端支持仍待本项目验证。证据：W-作者说明及ICLR正式摘要。

### 3.4 检索深度：外置分类与模型内部反思

**Adaptive-RAG** [G04]｜问题：所有问题都检索会浪费时间，只检索一次又难处理多跳问题，固定RAG流程无法匹配问题复杂度。

方案：先准备无检索、单步检索和迭代检索三种处理策略；再依据不同策略能否答对及数据集特征自动构造复杂度标签，训练较小LM分类器；推理时先分类，再进入相应流程，在答案质量和检索成本之间折中。关键是分类标签与下游策略表现相连，而非只凭人工认定“这题复杂”。本项目可以照此比较同一请求在不同配置下的完成结果，但原文的“小分类模型”相对大生成器而言，不能直接认定适配0.8B手机系统。证据：W-论文及NAACL页面。

**Self-RAG** [G05]｜问题：固定检索次数容易引入无关证据，生成器也常不会主动判断检索是否必要、证据是否支持答案。

方案：先用离线critic产生检索与评价相关的reflection token监督，训练生成模型内化这些判断；推理时由模型按需发出检索标记，并评估资料相关性、事实支持和回答效用；再按片段评价候选续写，使证据判断参与生成选择。其贡献是把检索和自我评价嵌入生成过程，运行时不必增加独立前置分类器，但整个训练流程仍有critic。借鉴到规则编写时，示例可提供结构，真实设备ID与参数范围仍应来自当前家庭接口。证据：W-论文与作者仓库。

### 3.5 模型路由与后验升级：在什么时点支付额外计算

**RouteLLM** [G06]｜问题：统一调用强模型费用高，统一用弱模型又损失质量，仅凭模型大小或人工规则难以预测哪些请求值得升级。

方案：从强弱模型的回答偏好中学习router，并通过数据增强扩大可用监督；让router预测强模型相对弱模型的优势，再以阈值调节质量与调用成本；同时考察策略向其他模型组合迁移的能力。选择发生在回答生成前，因此不必先支付一次弱模型作答成本。对本项目有价值的是“额外计算是否带来收益”的监督目标，原任务选择两个模型，不能直接等同于同一模型thinking开关，也未提供手机部署证据。证据：W-论文及Berkeley项目页。

**FrugalGPT** [G07]｜问题：不同LLM服务价格与能力差异很大，始终购买最强模型会浪费预算，而便宜模型是否答对通常要看输出才知道。

方案：先学习基于问题与回答的质量评分器，原文案例采用DistilBERT回归；再在预算约束下优化模型级联顺序与接受阈值，推理时从便宜服务开始，评分不足才继续调用后续模型。它把一次低成本尝试变成升级依据，同时计算级联产生的累计成本。本项目可借鉴“快速路径失败后有限升级”，但必须计入先前尝试、校验和重建上下文的时间；原方案包含评分器与策略学习，不能整体称作免训练。证据：W-正文§3—4。

**GlimpRouter** [G08]｜问题：按整题固定分给大或小模型，忽略了推理过程中各步骤难度变化；若先完整生成再判定，又会支付大量试错成本。

方案：在每个推理步骤先让小模型只生成首个token，用其概率分布的熵估计当前不确定性；低于阈值由小模型继续，否则把这一步交给大模型，使探测开销被限制在极短前缀。该门控无需新增训练，体现了利用低成本运行信号进行逐步骤协作。它依赖两模型、logits和可划分的推理步骤，不能直接替换为单模型开关；在本项目中更适合作为选择信号的参考。证据：W-论文摘要及作者实现。

### 3.6 时间感知与逐轮预算：优化用户实际等待

**Timely Machine** [G09]｜问题：token数无法代表Agent完成任务的真实时间，工具调用与环境延迟变化时，固定推理预算可能让任务超时。

方案：构建TimelyEval，在不同工具和环境延迟下按墙钟时间评测；给Agent提供计时工具或时间反馈，并用带不同预算的教师轨迹进行冷启动SFT；再通过强化学习训练其在截止时间内调整推理和工具行为。它把“还有多少时间”变成运行中的决策依据，同时区别模型耗时与工具耗时。对家居系统可直接借鉴这类数据和评价，但设备通信、回读、用户现实等待与模拟环境时间需要分别记录。证据：W-正文、Timer说明及ACL页面。

**TAB** [G10]｜问题：多轮Agent各轮难度不同，平均分配thinking预算会浪费简单步骤，早期过度消耗也会挤压后续关键步骤。

方案：把预算分配建模为含历史、剩余预算和当前任务的序列决策；由独立Budgeter逐轮给Solver分配token，再用GRPO及全局预算约束训练分配策略；通过跨任务迁移检验其能否从辅助训练任务推广到工具交互等场景。它同时考虑单轮价值与整条轨迹成本，评价包含Budgeter自身耗时。原文预算模型使用1.7B／4B，直接并排部署会超过本项目0.8B主模型规模，宜先借鉴标签和预算档位设计。证据：W-v4正文§3—4。

### 3.7 整体Harness与端云协作：配置可以作为优化对象

**Adaptive-GEPA** [G11]｜问题：异质请求需要不同工具、提示和推理配置，用一套固定Harness容易平均化，多套程序各自优化又难以协调分工。

方案：在模型权重固定时，共同搜索router指令、各专门程序及可读职责描述，让不同请求进入合适流程；再依据程序处理请求的重叠关系对齐角色，合并不同搜索分支中的有效改进。实验允许程序选取Qwen3-8B快慢配置与检索，把完整执行流程纳入离线优化。它与当前研究的Harness定位较接近，但未要求为router另训分类权重；离线搜索成本和在线路由调用仍需单独统计，不能因固定权重就称零成本。证据：W-论文正文。

**Bridging On-Device and Cloud LLMs** [G12]｜问题：外置路由与本地模型后训练割裂，难随本地能力变化准确判断何时求助，固定依赖云端又削弱端侧收益。

方案：让本地模型把调用云端作为自身策略的一部分，通过强化学习同时学习解题与求助；采用分层奖励平衡答案质量和云端使用成本，再配合组策略优化与自适应提示筛选，缓解训练中策略退化。它将“本地能做多少”与“何时交出去”联合适配，运行时选择可由本地模型承担。对于纯本地家居Harness，可借鉴能力与选择共同训练的思路；论文中的云端路径需要网络，不应直接写入纯离线部署主线。证据：W-作者论文及ICML正式页。

**HybridFlow** [G13]｜问题：按完整请求进行静态端云路由，无法利用子任务依赖、可并行性及实时资源变化，质量、延迟和费用也难同时兼顾。

方案：将任务组织成依赖DAG，明确哪些子任务必须等待、哪些可并发；在就绪子任务上采用动态收益成本模型，结合质量收益、token／API成本和运行时延迟决定端云去向，再按依赖调度执行。它把请求级二选一细化成资源感知的子任务调度。对本项目可借鉴混合指令的依赖表达和时间核算，但不能据此认定需要端云协作；本轮只核到正式页与摘要，未核定效用参数如何拟合及全部训练细节。证据：W-摘要，保留这一阅读边界。

### 3.8 解码加速与目标模型：减少执行成本

**SchemaWeaver** [G14]｜问题：手机LLM工具调用的decode阶段受内存带宽约束，逐token生成结构化参数会造成长延迟，单纯增加算力难以解决。

方案：利用工具schema为并行解码提供结构约束，使一次decode pass产生多个token，减少逐步读取模型权重的轮数；将该机制接入移动推理引擎，无需新增模型训练或修改模型权重，并在多种移动SoC与模型族上验证。它针对的是已经决定调用工具后的生成成本，与请求分流相互补充。本文只核到作者摘要，未把内部算法强拆成未经确认的模块；即便schema保证格式，也仍需检查设备绑定和动作语义。证据：W-作者摘要。

**小模型推测解码实证** [G15]｜问题：面向大模型的推测解码收益不一定适用于1—2B主模型，因为小模型本身便宜，生成草稿与验证的额外负担可能抵消加速。

做法：系统比较五类方法及三个模型家族，把草稿产生、验证和主模型计算成本拆开；对照独立草稿模型、自草稿与检索等路线，分析加速或变慢由哪个环节主导，再据此归纳低额外成本方法更有利的条件。它是一项实证比较，并未提出请求分类器。对本项目的直接价值是先量化草稿成本，避免把大模型的倍速结论套到0.8B手机推理；最终还应以整条工具任务耗时判断收益。证据：W-出版页与PDF摘要／引言。

**目标模型卡 [M01]。** 若采用Qwen3.5-0.8B，官方卡确认支持thinking与non-thinking，默认后者，开关通过请求／模板配置传入，不能照搬Qwen3软开关字符串。模型卡还提示0.8B思考循环，因此深入路径需有预算和终止处理。模型卡说明接口与已知行为，未提供本项目手机任务结果；最终换用其他checkpoint时应重新核对。

### 3.9 已核实的硬件证据：local不等于手机

| 工作 | 本次已核到的实验设置 | 可以怎样使用 |
|---|---|---|
| AdaHome [H01] | Llama 3.2-3B、Ollama、AMD Ryzen 5 220 CPU和16GB内存；论文§4 | 低成本本地CPU系统的架构比较，不是手机成绩 |
| VCU-LLM [H02] | Raspberry Pi 5、Llama3.2-1B INT8及HA真实设备案例 | 家庭边缘设备证据；手机需要重测 |
| LocalIntent [H04] | Apple M4 MacBook Air、16GB、Ollama，2B—9B模型；§5.2 | 本地笔记本的输出与时延实验，不含物理执行 |
| Trail [H12] | NVIDIA RTX A4500；selector用Transformers、生成式基线用vLLM | 方法和注册表接地参考，不能用其亚秒时延预测手机 |
| Thinkless [G02] | 1.5B主模型，训练使用4张H100 | 小参数模型学习快慢策略的证据；训练设备不代表部署设备 |
| TAB [G10] | 1.7B／4B Budgeter，Solver另行提供；统计包含预算器开销 | 可借鉴分配机制；不作为0.8B单模型手机原型 |
| Sonata [G03] | 作者页列出8B及更大模型上的表示预测与预算实验 | 可借鉴轻量头；本次未取得手机运行证据 |
| SchemaWeaver [G14] | 作者摘要明确在移动SoC和多种模型族上实验 | 与手机结构化工具调用最直接相关的优化来源 |

其余作品若本次只核到方法或官方摘要，本文不填写未经核实的手机型号、内存占用或速度。研究机制适用与部署性能成立是两项需要分别验证的结论。

## 4. Harness有没有专门分类器：本地源码核验

### 4.1 三个代码快照

| 工程 | 本地核验位置与快照 | 实际看到什么 | 本次能得出的结论 |
|---|---|---|---|
| PhoneClaw | `Agent/Engine/Router.swift`、`GuardedSkillRouter.swift`、`PromptPipelineHelpers.swift`；`31bf61d` | 触发词匹配、最近Skill延续、规则路由、可选系统模型路由、主模型短探测 | 有明确路由模块；所查路径组合规则与已有模型调用，无独立训练分类权重的证据 |
| smolagents | `src/smolagents/agents.py`；`2689e45` | `MultiStepAgent._run_stream`、`ToolCallingAgent._step_stream`、可选`planning_interval` | 所查标准循环直接组装消息与工具并调用模型，不要求先运行独立任务分类器 |
| Android Agent Runtime | `ModelClient.kt`、`NativeRoundRunner.kt`；`424df4d` | 请求含messages、tools、system、modelRef；模型引用可带variant | 提供配置和运行控制落点；所查调用链未见自动快慢分类器，不能由variant字段推出自动策略 |

这些是本地2026-11-19保存的快照，未更新远端、未在本次编译或真机运行。C-源码结论限定在所列路径，来源入口分别见[F01]、[F02]、[F03]。

### 4.2 PhoneClaw最有代表性的细节

`Router.swift` 的 `matchedSkillIds` 使用Skill元数据匹配，并允许根据前文维持Skill上下文；`GuardedSkillRouter.route` 直接用规则判断解释、日历、提醒、翻译等请求。规则没有命中时，`modelIntentRoutedSkillIds` 组装候选Skill描述，调用 `runIsolatedInferenceProbe`，输出上限设为12 tokens，再检查返回的候选ID。[F01]

进一步追到 `PromptPipelineHelpers.swift`，探测调用实际复用 `inference.generate`，临时修改采样与输出上限，完成后恢复配置并重置KV会话。这说明代码注释里的“模型分类器”在该路径上是**已有推理对象的一次短调用**，没有证据表明新增了专门训练的小模型。

这个例子还揭示：短标签并非完全免费，它可能导致额外prefill或KV会话切换。另一方面，该路由主要选择Skill和上下文处理流程。`effectiveEnableThinking` 又与配置开关及模型能力有关，不能把“Skill路由”直接称为“自动按任务时限切换thinking”。

### 4.3 框架和官方资料怎样表达路由

LangGraph 官方工作流示例以 `llm.with_structured_output(Route)` 得到分类标签，再通过条件边进入不同节点。[F04] 这是复用LLM实现路由，不要求先训练专用分类器。其循环中的工具调用条件边，又是另一种“模型已经选了工具后由程序执行”的控制流，二者不应混称。

Anthropic 的官方工作流说明同样允许用LLM或传统分类模型／算法完成routing。[F05] 因而，**Harness可以提供一个选择器接口，但具体使用规则、提示分类、微调模型还是程序校验，应由领域任务和开销决定。**

## 5. 几种实现怎样选：回答“要不要另训”

### 5.1 候选机制的工程与研究代价

| 实现 | 是否新增训练 | 运行成本主要来自哪里 | 适合什么阶段 | 代表来源 |
|---|---|---|---|---|
| 显式模式／确定性规则 | 无 | 文本与上下文规则检查 | 用户已进入规则编辑页，或指令意图明确；作为基线 | PhoneClaw、LocalIntent兜底 |
| 复用主模型短分类 | 无新增训练也可试 | 一次prefill、少量解码、缓存切换 | 最容易验证的初版；分类与生成可使用同一权重 | AdaHome、CIDER、LocalIntent |
| 编码器＋小分类头 | 是，训练分类头或编码器 | 额外模型常驻、一次前向、内存与后端调度 | 类别相对稳定、已有标注、逐请求额外LLM调用开销较大 | VCU-LLM |
| hidden state预测头 | 是 | 主模型prefill后的小头与接口开销 | 引擎可暴露内部表示，愿意做后端集成 | Sonata |
| 主模型模式／路由token | 是，SFT／RL内化策略 | 少量决策输出；无需第二模型，但可能误选 | 领域agent训练已展开，数据可覆盖不同配置 | AdaptThink、Thinkless、Self-RAG |
| 验证后再升级 | 门控可不训练；生成器仍可训练 | 失败样本会支付前一次生成成本 | 有确定性校验、规则测试或明确执行反馈 | FrugalGPT思路、LocalIntent修复 |
| 熵／分数阈值 | 可免新增训练 | 取得logits或已有分数、阈值校准 | 信号与正确率关系可验证 | GlimpRouter、EchoLIFE |

**分类头很小，不等于整套分类器很小。** VCU式方案通常还需编码器；Sonata式方案复用主模型表示却需要内部接口。主模型短分类节省权重，却可能增加一次完整请求。选择时应统一统计延迟、峰值内存、能耗和维护成本。

### 5.2 分类标签应分清“描述请求”与“决定最优配置”

```text
请求的语义标签：即时控制、状态查询、规则编写、澄清、拒绝
    ↓ 提供流程和输出约束
候选配置的实测结果：是否正确、耗时、检索量、工具次数、修复与副作用
    ↓ 提供选择策略的监督
在给定用户响应要求与手机预算下，选择有收益的处理配置
```

给请求标注“规则类”只能证明系统识别了输出需求；要训练最优配置选择，还需要知道该请求在不同配置下表现如何。可以借鉴Adaptive-RAG的结果生成标签、AdaptThink／Thinkless的模式训练、Timely Machine的时间反馈。[G01]、[G02]、[G04]、[G09] 这是本文的训练建议，尚未在本项目实现。

例如，一个固定模板的“每天22点关灯”可能不用长思考；“明天开始，工作日22点关客厅灯，但有人看电视就延后，最晚23点”则需要处理条件、时间和例外。额外检索也只在它补充有用信息时启用。

### 5.3 不把任务类别和响应要求合并成一个标签

| 请求 | 语义性质 | 响应要求与配置判断 |
|---|---|---|
| “把客厅灯打开” | 即时控制 | 短生成＋必要验证；尽快生效 |
| “太冷了，帮我调一下” | 模糊即时控制 | 保持交互及时；使用状态和偏好，缺信息时澄清 |
| “一分钟后关闭烤箱” | 一次性预约 | 未来动作不意味着现在可以慢处理；预约必须及时建立 |
| “每天十点关闭客厅灯” | 持久规则 | 可接受编写过程，但不必默认长推理 |
| “立即关灯，再帮我建立每天十点关灯的规则” | 混合请求 | 可区分立即动作与后续编写；记录依赖、权限和各自结果 |

本项目可以先采用两档配置，但保留“任务输出类型”和“允许等待时间”两个独立字段。具体秒数应由手机实测与交互研究决定，此前讨论的约三秒只是设计目标。

## 6. 与当前研究的结合方式

### 6.1 一个足够小的候选Harness

以下结构是本文综合判断，用于后续讨论，不是已拍板规格。它不依赖多Agent、复杂工作流或多个常驻大模型。

```text
请求＋近期对话＋精简家庭能力摘要
                     ↓
配置选择器：第一版可比较规则与同模型短分类
                     ↓
      ┌─────────────────────┬────────────────────────┐
      │ 即时交互配置        │ 规则编写配置           │
      │ non-thinking优先    │ 有限thinking按需启用   │
      │ 当前状态按需查询    │ 检索模板／能力说明     │
      │ 精简动作与回读      │ 生成、测试、呈现和修改 │
      └─────────────────────┴────────────────────────┘
                     ↓
共享能力绑定、参数校验、预算控制、执行器和轨迹记录
                     ↓
即时结果／规则草稿或部署结果／必要澄清／明确拒绝
```

三项工作仍然连成一条线：Harness组织交互，领域数据与SFT／RL让小模型具备这些运行能力，针对性推理优化让其在手机上可用。统一MCP和代表性HA插件承担真实接地与迁移验证；无需以插件数量作为论文中心。

### 6.2 同一模型下，配置切换具体改什么

| 配置项 | 即时交互候选 | 规则编写候选 | 控制归属 |
|---|---|---|---|
| 模型权重 | 同一checkpoint | 同一checkpoint | 模型加载器 |
| thinking | 默认关闭或很小预算 | 允许但有上限；简单模板仍可关闭 | Harness＋推理后端 |
| 输入上下文 | 相关设备能力、近期指代、必要状态 | 触发条件、既有规则、示例和能力说明 | 上下文组装器 |
| 工具集合 | 查询、控制、回读 | 检索、规则检查、测试、保存／部署 | 工具注册与权限层 |
| 输出 | 精简动作、确认、澄清或拒绝 | 规则结构、行为摘要、验证诊断 | 分支schema与解析器 |
| 失败处理 | 有限修复，无法判断则澄清 | 测试反馈后有限修订 | 确定性控制流 |

任务选择可以发生在两次模型调用之间。常见API不会允许在一次正在进行的生成中随意更换工具schema和模板；若生成中途才决定需要额外材料，通常应发出检索工具调用并开始下一步，或由Harness明确重组请求。对已经执行的物理动作，要避免“升级重试”产生重复写入。

### 6.3 数据与训练应收集什么

建议将每条请求与家庭快照、输出类型、所需上下文、候选配置、执行轨迹、验证结果和耗时关联。对同一请求比较non-thinking／有限thinking与无检索／有检索，才能区分收益来自思考还是知识补充。不同配置共享同样的设备真值与评判标准。

SFT可以同时学习简洁控制、规则编写、澄清和错误修复；若需要模型内模式选择，再增加明确的配置监督。RL可围绕任务正确完成、有效工具使用和时间预算训练，不必把“路由器”独立做成一篇算法工作。执行权限、参数范围和不可逆动作检查仍归确定性执行层。

对规则，验证不能止于JSON或YAML可解析：至少覆盖应触发、不应触发、条件不满足、设备不可用等代表性情境。对即时控制，接口返回成功与设备状态实际改变应分别记录。

### 6.4 判断分类器是否值得增加的证据

| 要回答的问题 | 需要的对照或记录 |
|---|---|
| 按需配置是否有价值 | 固定快速、固定深入、简单类别分流与按需配置，使用同一模型和相同任务 |
| 独立分类器是否比主模型短分类划算 | 统计选择阶段延迟／内存、误路由、后续成功率；包含缓存重建成本 |
| 额外思考是否有用 | 在同样RAG与工具条件下开关thinking |
| RAG是否有用 | 在同样推理预算下开关检索；检查示例是否泄漏测试答案 |
| 路由是否只记住类别 | 相同任务改变响应要求，相同响应要求改变难度；测试未见措辞和家庭 |
| 用户是否受益 | 等待容忍、重复命令、纠正次数、任务放弃、信任和可控感 |
| 端侧是否真正成立 | 手机型号、后端、量化、冷热启动、连续运行、P50／P95和峰值内存／能耗 |

总体可以报告“给定响应预算内的正确完成比例”，同时保留不设截止时间的成功率和各阶段耗时。首次文字反馈、首次有效设备动作、全部动作回读完成应分开；任务本身等待设备洗完、房间降温的时长也应单列。

## 7. 本轮结论与优先阅读入口

**已有证据充分说明：按请求配置推理、检索和验证是可以实施的系统路线，专门训练独立分类器只是其中一个选项。** 在家居领域，AdaHome、CIDER和LocalIntent都提供提示式选择的直接例子；VCU-LLM提供独立训练分类器的例子；EchoLIFE提供阈值触发额外推理的例子。通用研究则覆盖模型内模式训练、hidden state预测、预算分配和端云求助等更多实现。

对当前项目，适合优先比较的是“规则／显式交互模式”和“同一模型短分类”两个低实现负担版本；如果选择开销或误分成为实测瓶颈，再考虑独立编码器分类器或hidden state头。如果领域SFT＋RL本来就是主线，则模型内配置选择也值得纳入训练候选。这个顺序是本文建议，不是文献已经证明的唯一最佳方案。

| 阅读目的 | 优先来源 | 要取出的具体材料 |
|---|---|---|
| 先搭一个能解释清楚的家居分流 | AdaHome、LocalIntent、CIDER | 分类提示、输出类别、分支上下文及失败行为 |
| 判断要不要独立分类器 | VCU-LLM、Adaptive-RAG、Sonata | 输入特征、标签来源、训练方式、真实选择开销 |
| 将配置决策融入训练 | AdaptThink、Thinkless、Self-RAG | 长短配对／模式标记、冷启动和RL策略 |
| 将工具与设备等待纳入预算 | Timely Machine、TAB | 墙钟反馈、逐轮预算与控制器自身成本 |
| 借鉴实际Harness实现 | PhoneClaw、smolagents、Android Agent Runtime | 选择落点、工具组装、模型配置、KV切换与执行记录 |
| 形成手机优化实验 | SchemaWeaver、小模型推测解码实证、目标模型卡 | 解码瓶颈、草稿成本、模板兼容和终止行为 |

仍待本项目确认的是：0.8B具体checkpoint、手机与运行后端、两类路径的能力上限、检索语料和响应预算。本文没有运行新模型或复现实验，也没有将任何服务器速度外推为手机结果。

## 8. 来源与本地文件索引

### 8.1 智能家居来源

下表“正文”均指与本次问题相关的章节核读，不表示每篇全文逐字重读。相同论文的重复副本不重复计为研究工作。

| ID | 论文与外部来源 | 本地来源／检查范围 |
|---|---|---|
| H01 | [AdaHome: An Adaptive Smart Home Assistant using Local Small Language Models，arXiv v2，注明ICMI 2026扩展稿](https://arxiv.org/html/2607.18034v2) | [本地全文](<../论文/0520_方法相关的论文/14_2026_arXiv_AdaHome-Adaptive-Assistant-Small-Language-Models_自适应小模型助手_中.txt>)；§3、§3.1、分类误差及附录提示入口 |
| H02 | [VCU-LLM: Prompt-efficient On-device Large Language Model for Vague Command Understanding in Smart Homes，IMWUT 2026](https://doi.org/10.1145/3810190) | [本地全文](<../论文/1111_端侧相关的论文/03_VCU-LLM_IMWUT-2026_中文.txt>)；§4.1.1、§4.2.4、§5.3及真实部署 |
| H03 | [On-Device Intent Reasoning for Smart Home Agents Via Ontology-Augmented sLLMs，IEEE Access 2025](https://doi.org/10.1109/ACCESS.2025.3634621) | [CIDER本地全文](<../论文/1111_端侧相关的论文/01_CIDER_IEEE-Access-2025_中文.txt>)；§III、§IV-C、分类与消融 |
| H04 | [LocalIntent: Outcome-Specific Structured Generation for Backend-Compatible Smart Building Automation with Local LLMs，arXiv 2026](https://arxiv.org/html/2610.23511v1) | [本地全文](<../论文/1111_端侧相关的论文/04_LocalIntent_arXiv-2026_中文.txt>)；§3—4、§5.6 |
| H05 | [Retrieval-augmented Generation of Enhanced Trigger-action Programming Rules in Smart Home，IMWUT 2026](https://doi.org/10.1145/3789673) | [HomeGenii本地全文](<../论文/1111_规则相关的论文/06_HomeGenii_IMWUT-2026_中文.txt>)；§5.2—5.5与用户研究；机制依据本地正文，出版页抓取受限 |
| H06 | [EchoLIFE：基于LLM引导主动声学感知的零样本居家ADL识别，DOI入口](https://doi.org/10.1145/3832027) | [本地全文](<../论文/1111_其他相关的论文/06_EchoLIFE_IMWUT-2026_中文.txt>)；§6.2—6.3、§7.6.5；IMWUT信息依据本地首页，本轮未取得外部出版正文 |
| H07 | [MiCU: End-to-End Smart Home Command Understanding with Large Language Model，arXiv 2026](https://arxiv.org/abs/2606.01099)；[作者仓库](https://github.com/xiaomi-research/iot_spec_llm) | [本地全文](<../论文/0520_方法相关的论文/12_2026_arXiv_MiCU-End-to-End-Command-Understanding_端到端指令理解_中.txt>)；训练及Token Compression章节 |
| H08 | [Leveraging LLMs for Efficient and Personalized Smart Home Automation，arXiv 2026](https://arxiv.org/abs/2601.04680) | [IoTGPT本地全文](<../论文/0520_方法相关的论文/08_2025_ACM-CHI_LLMs-Efficient-Personalized-Smart-Home_大模型高效个性化智能家居_中.txt>)；本地摘要、引言与任务复用段落；不沿用文件名中的会议标注 |
| H09 | [Proactive Rejection and Grounded Execution: A Dual-Stage Intent Analysis Paradigm for Safe and Efficient AIoT Smart Homes，arXiv 2026](https://arxiv.org/abs/2603.16207) | [DS-IA本地全文](<../论文/0520_方法相关的论文/11_2026_arXiv_Proactive-Rejection-Grounded-Execution-Intent-Analysis_双阶段意图分析范式_中.txt>)；本地意图路由、执行验证章节及联网摘要 |
| H10 | [SMH-Bench: Benchmarking LLM Agents for Environment-Grounded Reasoning and Action in Smart Homes，arXiv 2026](https://arxiv.org/abs/2606.01912) | [本地英文全文](<../论文/0524_4个bench/03_2026_arXiv_SMH-Bench-Environment-Grounded_EN.txt>)；§4.3及交互／thinking比较 |
| H11 | [HomeFlow: A Data Flywheel for Smart Home Agent Training with Verifiable Simulation，arXiv 2026](https://arxiv.org/abs/2606.01230) | [本地英文全文](<../论文/0520_方法相关的论文/19_2026_arXiv_HomeFlow-Data-Flywheel-Smart-Home_EN.txt>)；本地索引及现有任务整理、联网摘要，非本轮全文重读 |
| H12 | [Trail: Accurate Local Smart Home Control Using Decision Models，arXiv 2026](https://arxiv.org/html/2611.00610v1) | 本地原有论文库未发现对应文件；W-正文§5.2及§7.2；现已下载[PDF](<../论文/1125_自适应推理与端侧Agent相关的论文/01_H12_Trail_类型化决策家居控制.pdf>) |

### 8.2 通用AI与端侧方法来源

| ID | 来源及版本 | 本轮证据与用途 |
|---|---|---|
| G01 | [AdaptThink: Reasoning Models Can Learn When to Think，2025](https://arxiv.org/html/2505.13417v1) | 作者全文／摘要；RL模式选择 |
| G02 | [Thinkless: LLM Learns When to Think，NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/de2ad3ed44ee4e675b3be42aa0b615d0-Abstract-Conference.html)；[方法正文](https://arxiv.org/html/2505.13379v1) | 控制token、DeGRPO和1.5B设置 |
| G03 | [Adaptive Thinking: Large Language Models Know When to Think in Latent Space，Apple／ICLR 2026](https://machinelearning.apple.com/research/adaptive-thinking) | 作者研究说明与ICLR正式摘要；Sonata预测头；非手机实测证据 |
| G04 | [Adaptive-RAG: Learning to Adapt Retrieval-Augmented Large Language Models through Question Complexity，NAACL 2024](https://aclanthology.org/2024.naacl-long.389/)；[论文](https://arxiv.org/abs/2403.14403) | 分类器、三档检索策略及自动标签 |
| G05 | [Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection，ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/25f7be9694d7b32d5cc670927b8091e1-Paper-Conference.pdf)；[作者仓库](https://github.com/AkariAsai/self-rag) | 按需检索、reflection tokens与训练流程 |
| G06 | [RouteLLM: Learning to Route LLMs with Preference Data，2024](https://arxiv.org/abs/2406.18665)；[Berkeley项目页](https://sky.cs.berkeley.edu/project/routellm/) | 偏好训练、强弱模型选择；未声称手机运行 |
| G07 | [FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance，2023](https://arxiv.org/html/2305.05176v1) | W-正文§3—4；学习评分器、阈值与级联顺序 |
| G08 | [GlimpRouter: Efficient Collaborative Inference by Glimpsing One Token of Thoughts，2026](https://arxiv.org/abs/2601.05110)；[作者实现](https://github.com/Zengwh02/GlimpRouter) | 首token熵、免训练逐步骤路由；两模型路线 |
| G09 | [Timely Machine: Awareness of Time Makes Test-Time Scaling Agentic，ACL 2026](https://aclanthology.org/2026.acl-long.211/)；[方法与Timer正文](https://arxiv.org/html/2601.16486v1) | 墙钟时间、SFT＋RL；发表状态以ACL页为准 |
| G10 | [Not All Turns Are Equally Hard: Adaptive Thinking Budgets For Efficient Multi-Turn Reasoning in Agents，2026-11-15 v4](https://arxiv.org/html/2604.05164v4) | TAB正文；独立Budgeter的大小与训练 |
| G11 | [Adaptive-GEPA: Make Your Harness Fit Heterogeneous Requests，2026预印本](https://arxiv.org/html/2609.38762v1) | router／程序文本优化，固定权重，不同推理与检索配置 |
| G12 | [Bridging On-Device and Cloud LLMs for Collaborative Reasoning: A Unified Methodology for Local Routing and Post-Training，ICML 2026](https://proceedings.mlr.press/v306/fang26d.html) | 正式页与作者论文；RL内化端云求助 |
| G13 | [HybridFlow: Resource-Adaptive Subtask Routing for Efficient Edge-Cloud LLM Inference，ICML 2026](https://proceedings.mlr.press/v306/dong26g.html) | 正式页／摘要；DAG、动态效用；实现训练细节未全核 |
| G14 | [SchemaWeaver: Accelerating On-Device Mobile Agentic AI via Schema-Guided Parallel LLM Decoding，2026预印本](https://arxiv.org/abs/2610.17436) | 作者摘要；手机schema解码加速，非路由方法 |
| G15 | [An Empirical Study of Speculative Decoding for Small Language Models，EACL 2026](https://aclanthology.org/2026.eacl-long.255/) | 出版页与PDF摘要／引言；小模型草稿开销 |
| M01 | [Qwen3.5-0.8B官方模型卡](https://huggingface.co/Qwen/Qwen3.5-0.8B) | Quickstart、Thinking Mode与Agentic Usage；模型能力及参数传递，不作为手机实验 |

### 8.3 Harness源码与官方工作流资料

| ID | 本地／在线证据入口 | 核验范围 |
|---|---|---|
| F01 | [PhoneClaw本地Router](<../../on device harness projects/PhoneClaw/Agent/Engine/Router.swift>)；[规则路由](<../../on device harness projects/PhoneClaw/Agent/Engine/GuardedSkillRouter.swift>)；[探测调用](<../../on device harness projects/PhoneClaw/Agent/Engine/PromptPipelineHelpers.swift>)；[冻结提交](https://github.com/kellyvv/PhoneClaw/tree/31bf61d3219f597f62b7672f94475148bca5de19) | C-源码；未将条件编译的系统模型分支视为所有手机可用 |
| F02 | [smolagents本地循环](<../../on device harness projects/smolagents/src/smolagents/agents.py>)；[冻结提交](https://github.com/huggingface/smolagents/tree/2689e450364d451a0afa0a5e883d12a031c125dd) | 标准ToolCallingAgent与可选planning_interval |
| F03 | [Android Runtime模型请求](<../../on device harness projects/android-agent-runtime/agent-api/src/main/kotlin/cc/noharry/agent/spi/model/ModelClient.kt>)；[单轮执行](<../../on device harness projects/android-agent-runtime/agent-runtime/src/main/kotlin/cc/noharry/agent/kernel/core/loop/NativeRoundRunner.kt>)；[冻结提交](https://github.com/NoHarry/android-agent-runtime/tree/424df4dd4c4dd73f06e708121157c9aa8cb09cbf) | 请求与variant的调用链；不是全仓无分类器证明 |
| F04 | [LangGraph官方Workflows and Agents源码文档](https://github.com/langchain-ai/docs/blob/main/src/oss/langgraph/workflows-agents.mdx) | W-官方文档；结构化输出路由＋条件边示例 |
| F05 | [Anthropic：Building effective agents](https://www.anthropic.com/research/building-effective-agents) | W-官方工程资料；明确允许LLM或传统分类算法实现routing |

[H01]: https://arxiv.org/html/2607.18034v2
[H02]: https://doi.org/10.1145/3810190
[H03]: https://doi.org/10.1109/ACCESS.2025.3634621
[H04]: https://arxiv.org/html/2610.23511v1
[H05]: https://doi.org/10.1145/3789673
[H06]: https://doi.org/10.1145/3832027
[H07]: https://arxiv.org/abs/2606.01099
[H08]: https://arxiv.org/abs/2601.04680
[H09]: https://arxiv.org/abs/2603.16207
[H10]: https://arxiv.org/abs/2606.01912
[H11]: https://arxiv.org/abs/2606.01230
[H12]: https://arxiv.org/html/2611.00610v1
[G01]: https://arxiv.org/html/2505.13417v1
[G02]: https://arxiv.org/html/2505.13379v1
[G03]: https://proceedings.iclr.cc/paper_files/paper/2026/hash/96dd7b14cde7e0a5194eceedafb2f249-Abstract-Conference.html
[G04]: https://aclanthology.org/2024.naacl-long.389/
[G05]: https://arxiv.org/html/2310.11511v1
[G06]: https://arxiv.org/abs/2406.18665
[G07]: https://arxiv.org/html/2305.05176v1
[G08]: https://arxiv.org/abs/2601.05110
[G09]: https://aclanthology.org/2026.acl-long.211/
[G10]: https://arxiv.org/html/2604.05164v4
[G11]: https://arxiv.org/html/2609.38762v1
[G12]: https://proceedings.mlr.press/v306/fang26d.html
[G13]: https://proceedings.mlr.press/v306/dong26g.html
[G14]: https://arxiv.org/abs/2610.17436
[G15]: https://aclanthology.org/2026.eacl-long.255/
[M01]: https://huggingface.co/Qwen/Qwen3.5-0.8B
[F01]: https://github.com/kellyvv/PhoneClaw/tree/31bf61d3219f597f62b7672f94475148bca5de19
[F02]: https://github.com/huggingface/smolagents/tree/2689e450364d451a0afa0a5e883d12a031c125dd
[F03]: https://github.com/NoHarry/android-agent-runtime/tree/424df4dd4c4dd73f06e708121157c9aa8cb09cbf
[F04]: https://github.com/langchain-ai/docs/blob/main/src/oss/langgraph/workflows-agents.mdx
[F05]: https://www.anthropic.com/research/building-effective-agents
