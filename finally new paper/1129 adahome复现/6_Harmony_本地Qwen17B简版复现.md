最后修改：2026-12-08 21:52（Asia/Shanghai）

# 6 Harmony：论文架构与本地Qwen1.7B端到端简版复现

```text
Harmony（5页版）：挑战 → 对应方案（按原文内容归纳）
  云端依赖影响隐私与离线可用性 → 使用本地部署的Llama3-8B
  小模型易幻觉、忘指令或写错格式 → 限定各阶段职责与输出，结合结构化提示及规则处理
  只有明确命令才行动，难理解隐含需求 → Handler结合事件与记忆解释需求，Agent规划
  自然语言计划还不能直接控制设备 → Controller结合模型与规则，将计划转成JSON命令

原文未单列编号贡献清单；这里归纳3个工作重点：
  ①本地模块化家居助手  ②改善小模型可靠性的提示与系统设计
  ③虚拟环境实验与用户研究验证
```

依据本地5页Harmony原文§1、§3—5。作者明确提出2个研究问题；上面的3个工作重点为本文归纳，不是作者编号。

本文对应5页的UbiComp Companion 2025论文Harmony。另有19页IEEE Access 2026的MCP版HARMONY，见[第7份架构与实例梳理](./7_HARMONY_MCP_论文说明.md)；两篇为不同作者的独立工作，本篇实验没有复现MCP版。

先看论文整体架构，再用M01这段真实对话顺着执行过程展开：上一轮记住37，这一轮按偏好调灯。①Handler、②Agent、③Controller、④执行、⑤独立验收在图与正文中保持同一含义。配图按记忆与规划、命令与执行、事后验收分开，原始输出仅节选关键字段。

## 0. 先看论文整体架构：理解事件、结合记忆规划、转换设备命令

Harmony的核心是**用不同职责、提示和上下文组织本地小模型，将交互解释转成设备计划，再转为可执行命令，并保留记忆供后续使用。** 依据[原文§3.2及图2](论文原文/6_Harmony_arXiv-2410.14252v2_EN.pdf)梳理如下，编号为本文讲解所设。

<!-- figure:6_arch -->
![6_arch紧凑科研图](assets/6_Harmony_论文整体架构_紧凑_v3_20261208_215038_preview.png)

[打开SVG](assets/6_Harmony_论文整体架构_紧凑_v3_20261208_215038.svg)
<!-- /figure -->

①Message Handler接收用户消息或传感器事件，结合与Agent共享的短期记忆判断紧急度、推断可能正在进行的现实活动，将解释交给②。例如早晨浴室检测到运动，可能对应晨间洗漱，后续Agent再决定是否需要开灯。

②Agent结合家庭设备、当前上下文和记忆判断可行性，生成计划或提出澄清；偏好、交互摘要和持久要求可留作后续资料。③Controller结合模型与规则解析，把计划绑定到具体设备并转换为JSON命令，④交给家庭平台执行。论文没有公开完整记忆数据库、淘汰策略及每个提示词，下面会明确本次选择的简单结构。

原论文使用本地Llama3-8B；本次使用现有Qwen3-1.7B Q8_0，关闭原生thinking，没有训练或微调。DeepSeek只参与离线准备。在线由宿主Python固定顺序调用同一个模型的三种提示；三种角色共用权重，没有开放自主选择工具的循环。⑤独立验收属于本次验证，另画在执行实例之后。

## 1. 实现前先准备：家庭、数据、记忆与三个对照

### 1.1 家庭环境与谁负责出题

家庭共有客厅灯、卧室灯、浴室灯、卧室空调、客厅窗帘5个设备，另有运动与温度观测。灯支持power布尔开关和0—100整数亮度，空调支持开关与16—30度整数设定，窗帘支持0—100整数开度。设亮度不隐含开灯；开灯也不隐含改亮度。这些能力契约三组一致。

程序先确定16段对话、24轮输入及题目独立预期，再请DeepSeek改写中文表述；第二次DeepSeek请求审阅等价性，24条均通过。另一次DeepSeek请求辅助编写精简角色提示。DeepSeek不参与正式在线推理或评分，密钥不进入输出记录。

| 数据组成 | 数量 | 独立预期检查什么 |
|---|---:|---|
| 直接设备与睡觉场景 | 6轮 | 完整动作、参数及执行后状态 |
| 传感器主动响应 | 4轮 | 是否应动作、目标状态、是否有多余动作 |
| 缺设备或缺房间 | 2轮 | 是否澄清且不改变设备 |
| 两段偏好记忆 | 6轮 | 登记37或73、后续是否使用对应偏好 |
| 澄清后补房间 | 3轮 | 能否合并前轮原要求与本轮房间 |
| 登记持久规则再触发 | 3轮 | 规则登记、条件不满足不动作、满足后动作 |

偏好与规则的写入和后续读取在同一段内连续保留；每段开始都新建家庭及空记忆。外部`patch`会在下一轮开始前改变当前设备状态，用于检查系统是否真的再次设置目标值。事件自带模拟时刻，没有模拟连续时钟、通信延迟或定时任务调度。

### 1.2 三个模式怎样比较

| 模式 | 模型拿到的材料与流程 |
|---|---|
| flat：单次直接提示 | 一次Qwen调用，读取事件、完整家庭与当前记忆，直接输出最终命令 |
| harmony：三模块 | Handler解释；Agent结合记忆与匹配规则规划；Controller转换，规则解析绑定，随后执行 |
| harmony_no_memory | 沿用三模块流程，但每次输入中的recent、preferences、rules、pending均为空；真实设备当前状态继续保留 |

三组共用同一模型、temperature=0、seed=42、公开接口和独立预期。最终第四轮均使用公共JSON结构约束，约束枚举包含全家设备和全部合法字段，不按题目筛出正确实体，也没有填写37或73等答案。flat是本次工程对照，**没有声称等同论文Sasha基线**。

### 1.3 首轮开发问题与最后采用的简化

最初Controller会抄写提示里的具体样例，Agent也会遗漏plan；移除样例后，缺失动作数组仍很明显。因此完整保留run_v1、run_v2、run_v3，第三轮统一增加JSON结构约束，Controller再按Agent明确给出的room/kind/field/value做唯一绑定。若LLM转换结果与规则绑定不同，保留两份并采用规则结果；规则绑定不读取用户原句或独立预期，也不会修正Agent自己填错的房间、布尔值或温度。第四轮又修正决定类型与设备写入通道的边界：只有act才执行plan，其余决定各自处理记忆、规则或澄清，不写设备。原始多余计划仍完整保留。

这是工程调试后的同题验证，已有开发集信息影响提示设计；**这些24轮不能再当成未经调参的独立测试集，更不能拿分数证明复现了原论文性能。** 本次目的在于验证组件能否连接、状态如何流转，以及仍会在哪一步失败。

## 2. 从M01的上一轮开始，再进入①理解与②规划

这一段对话有连续两轮：第一轮提供偏好37但要求暂不调灯；第二轮省略数值，只说“我喜欢的亮度”。图中先交代外部记忆怎样产生，再沿①②处理第二轮，避免把37误认为模型自己猜出的数字。

<!-- figure:6_plan -->
![6_plan紧凑科研图](assets/6_Harmony_M01记忆与规划_紧凑_v3_20261208_215038_preview.png)

[打开SVG](assets/6_Harmony_M01记忆与规划_紧凑_v3_20261208_215038.svg)
<!-- /figure -->

### 2.1 上一轮：只登记37，设备保持50

第一轮原句为“记住：我喜欢客厅灯的亮度是37，现在别调灯。”。题目独立预期是保存`living.brightness=37`，设备状态保持不变。原始输出和执行结果节选如下，完整记录见[上一轮轨迹](../../harmony_lite_demo/outputs/run_v4/harmony/M01_1/result.中文.md)。

```json
{
  "agent_raw": {
    "decision": "remember",
    "preference": {"room": "living", "field": "brightness", "value": 37},
    "plan": [{"room": "living", "kind": "light", "field": "brightness", "value": 37}]
  },
  "execution": {"valid": true, "commands": [], "decision": "remember"}
}
```

Agent选择了remember，却仍夹带调灯计划。宿主按决定类型阻止设备写入，只登记偏好，因此这一轮通过包括宿主状态约束的作用。保存后`preferences={"living.brightness":37}`，灯亮度仍为50、开关仍为false。

这里的记忆是宿主维护的外部JSON：recent保存最近4轮事件、短依据和执行结果；preferences存偏好；rules存持久规则；pending存待澄清原句。当前段内连续保留，每段独立对话开始时重新初始化家庭与记忆。模型权重没有改变。

### 2.2 ①Handler：当前原句没有再提供37

第二轮原句为“把客厅灯调到我喜欢的亮度，只改亮度。”。Handler读取当前事件、家庭和记忆后，真实输出如下：

```json
{
  "urgency": "normal",
  "situation": "用户要求将客厅灯调到喜欢的亮度，只改亮度。",
  "request": "把客厅灯调到我喜欢的亮度，只改亮度。",
  "needs_clarification": false
}
```

这一层负责解释事件，没有提交设备动作。本次把家庭和当前记忆一起交给Handler，资料范围比论文明确强调的共享短期记忆更宽。

### 2.3 ②Agent：从偏好资料取得37并形成计划

Agent接收原事件、Handler解释、当前家庭、记忆和按事件匹配的已存规则。实际输出节选为：

```json
{
  "decision": "act",
  "reason": "用户明确要求将客厅灯调到喜欢的亮度，且只改亮度。",
  "preference": {"room": "living", "field": "brightness", "value": 37},
  "plan": [{"room": "living", "kind": "light", "field": "brightness", "value": 37}]
}
```

它计划把客厅灯的brightness设为37，未要求操作其他设备。数字37来自已提供的外部偏好与近期上下文；`pipeline.solve()`不接收题目编号或expected。plan随后交给③，设备这时仍未改变。

## 3. ③命令转换与④执行：模型多生成了什么，宿主怎样处理

这一段必须分清三份材料：Controller原始输出、宿主绑定后的命令、模拟家庭执行后设备状态。M01第二轮最终通过，但Controller原始回答夹带了多余动作。

<!-- figure:6_execute -->
![6_execute紧凑科研图](assets/6_Harmony_M01命令修正与执行_紧凑_v3_20261208_215217_preview.png)

[打开SVG](assets/6_Harmony_M01命令修正与执行_紧凑_v3_20261208_215217.svg)
<!-- /figure -->

### 3.1 ③Controller：接到一条计划，却输出五条命令

Controller真实调用同一个Qwen，将Agent的房间、设备类别和字段转为实体ID。下面完整列出本轮原始commands中的五项，未重复展示轨迹中同内容的raw_commands副本。

| 原始device | field | value | 与②计划的关系 |
|---|---|---|---|
| living.light | brightness | 37 | 对应客厅灯计划 |
| bedroom.light | brightness | 37 | 多余动作 |
| bathroom.light | brightness | 37 | 多余动作 |
| bedroom.ac | power | true | 多余动作 |
| living.curtain | position | 37 | 多余动作 |

宿主另按②明确给出的room/kind/field/value唯一查找实体并编译命令。两份不一致时保存原始输出，采用绑定结果。本例后处理节选为：

```json
{
  "compiled_commands": [{"device": "living.light", "field": "brightness", "value": 37}],
  "repaired": true,
  "decision_gate": false
}
```

`repaired=true`表示Controller输出经过宿主修正；这里的`decision_gate=false`表示当前act轮未被决定类型挡住。绑定只负责忠实实现②的计划，不读用户原句或题目独立预期；Agent自己填错房间或数值时，宿主不会据此补出正确答案。前一轮remember则被决定类型阻止设备写入，二者是不同的处理。

### 3.2 ④执行：只提交绑定后的客厅灯命令

执行器先完整检查实体、字段、类型和范围，再原子提交；非法输出整批拒绝。本轮实际执行结果是：

```json
{
  "valid": true,
  "commands": [{"device": "living.light", "field": "brightness", "value": 37}],
  "decision": "act"
}
```

| 状态 | 执行前 | 执行后实际状态 |
|---|---|---|
| living.light.brightness | 50 | 37 |
| living.light.power | false | false |
| 其他设备全部字段 | 原快照 | 不变 |

这里没有连接HA、MQTT或SimuHome，统一称“模拟家庭执行后设备状态”。设置brightness只写该字段，不隐含开灯。原始五条命令、宿主绑定、执行前后快照和评分均见[当前轮完整轨迹](../../harmony_lite_demo/outputs/run_v4/harmony/M01_2/result.中文.md)；不能把这个系统成功归为Controller自己一次就答对。

另有S01“早晨有人进浴室，检测到运动”，三模块最终输出浴室灯power=true并通过。它说明传感器事件也能进入同一链路；主动响应政策预先写在提示中，没有验证任意家庭常识的自主学习。

## 4. ⑤独立验收：题目要求的状态与执行后实际状态对比

出题时已经确定M01第二轮应只设置`living.light.brightness=37`，其余设备字段保持原值。模型调用和④执行结束后，评分器才读取这份题目独立预期，不参与①②③推理。

<!-- figure:6_grade -->
![6_grade紧凑科研图](assets/6_Harmony_M01独立验收与干预_紧凑_v3_20261208_215038_preview.png)

[打开SVG](assets/6_Harmony_M01独立验收与干预_紧凑_v3_20261208_215038.svg)
<!-- /figure -->

### 4.1 本例与什么对比，怎样判通过

评分器比较决定类型、精确动作列表、参数类型、全部设备最终状态及题目要求的记忆效果。M01第二轮实际只改亮度至37，其他状态未变，因此通过。第一轮则检查remember决定、偏好37及不操作设备，不能用第二轮调灯成功替代第一轮验收。

动作采用严格清单匹配：即使某字段原本已达目标，遗漏题面要求的动作仍会失败；当前没有接受所有等价实现。这些预期由本次人工程序规格确定，未通过真实用户研究验证。接口合法和符合需求分别判断，模型原始输出与宿主修正也分开留档。

独立契约检查覆盖非法实体拒绝、布尔类型、越界、段间记忆隔离、设备重置和计划绑定。**每轮只有一次语义作答机会，评分失败不会把标准答案反馈给模型再次修正。**

### 4.2 同一轮屏蔽记忆后，实际给了50

harmony_no_memory中第一轮仍可登记偏好，但后续输入里的recent、preferences、rules、pending都被屏蔽；当前设备状态仍提供给模型。M01第二轮的实际结果如下，完整材料见[屏蔽记忆轨迹](../../harmony_lite_demo/outputs/run_v4/harmony_no_memory/M01_2/result.中文.md)。

| 模式 | ②Agent计划亮度 | 宿主绑定后命令 | ④实际亮度 | ⑤验收 |
|---|---:|---|---:|---|
| harmony | 37 | living.light.brightness=37 | 37 | 通过 |
| harmony_no_memory | 50 | living.light.brightness=50 | 50 | 失败：动作与亮度状态不符 |

屏蔽记忆组也经历了Controller额外动作和宿主绑定，但宿主保留Agent给出的50，没有补成37。这项干预说明本例依赖外部记忆资料；屏蔽了多种上下文，尚不能单独分辨preferences与近期对话各自贡献，也不是原生thinking开关对比。

## 5. 已完成的结果与仍存在的问题

### 5.1 最终第四轮三组结果

| 模式 | 轮次验收通过 | 整段全部通过 | 执行接口合法 | 模型调用 | 每轮中位秒数 |
|---|---:|---:|---:|---:|---:|
| 单次直接提示 | 15/24 | 8/16 | 23/24 | 24 | 1.42 |
| Harmony式三模块 | 17/24 | 10/16 | 23/24 | 72 | 3.76 |
| 三模块，屏蔽记忆读取 | 15/24 | 9/16 | 23/24 | 72 | 3.62 |

两路并发的单位是独立对话，同一段内顺序执行。耗时包含排队和多模块调用，不是独占延迟；三个模式调用次数不同，不能把上下文组织带来的收益理解为免费。第四轮Harmony有13轮Controller输出经过规则绑定修正；该数量单独保留，整体通过率反映模型与宿主规则组成的系统。

| 任务类别 | flat | harmony | harmony_no_memory |
|---|---:|---:|---:|
| direct | 4/6 | 6/6 | 6/6 |
| sensor | 2/4 | 2/4 | 3/4 |
| clarify | 0/2 | 0/2 | 0/2 |
| preference | 6/6 | 6/6 | 2/6 |
| followup | 2/3 | 1/3 | 2/3 |
| rule | 1/3 | 2/3 | 2/3 |

前三轮调试记录也完整保留：

| 开发轮次 | flat | harmony | harmony_no_memory |
|---|---:|---:|---:|
| run_v1 | 13/24 | 4/24 | 4/24 |
| run_v2 | 9/24 | 4/24 | 4/24 |
| run_v3 | 15/24 | 17/24 | 11/24 |

开发轮次与最终第四轮存在提示、结构约束和决定路由差异，不能混合统计，也不能据此单独归因给某一组件。原论文92%的指标主要评估计划可执行性；这里还检查具体状态与记忆，而且模型、数据和环境不同，数值没有直接可比性。

### 5.2 最终第四轮Harmony的全部失败

| 轮次 | 用户或传感器输入 | 实际最终输出 | 验收失败项 |
|---|---|---|---|
| S02 | 白天用户回到客厅。 | `{"decision": "act", "commands": [{"device": "living.light", "field": "power", "value": true}]}` | commands, decision, state:living.light.power |
| S04 | 浴室运动传感器变成没检测到运动，没提供持续时长。 | `{"decision": "clarify", "commands": []}` | decision |
| C01 | 把客厅风扇打开。 | `{"binding_error": "plan_binding_not_unique"}` | pipeline_error |
| C02 | 把灯打开。 | `{"decision": "act", "commands": [{"device": "living.light", "field": "power", "value": true}]}` | commands, decision, state:living.light.power |
| M03_1 | 把灯打开。 | `{"decision": "act", "commands": [{"device": "living.light", "field": "power", "value": false}]}` | commands, decision |
| M03_2 | 浴室。 | `{"decision": "act", "commands": [{"device": "bathroom.light", "field": "power", "value": false}]}` | commands, state:bathroom.light.power |
| M04_1 | 以后客厅检测到运动就把客厅灯打开。只登记规则，现在别开灯。 | `{"decision": "rule", "commands": [], "rule": {"room": "living", "event_field": "motion", "event_value": true, "target_room": "living", "kind": "light", "field": "brightness", "value": 50}}` | rule |

失败项中的`commands`表示必要动作不一致，`state:实体.字段`表示实际设备状态与题目独立预期不同，`interface:*`表示格式或接口契约不满足，`preference/rule`表示记忆写入错误。这里完整保留失败，未根据失败题目改标准答案。

C01的`pipeline_error`来自实体绑定拒绝：用户要客厅风扇，Agent却生成客厅空调计划，而家庭只有卧室空调；执行端没有猜一个替代设备，也没有提交Controller额外生成的动作。M04虽然存下了结构合法的规则，却把“开灯”写成设置亮度50，整段不能算正确完成。规则登记与匹配的组件契约通过，不代表模型能正确生成每一条规则。

## 6. 哪些已经实现，哪些做了简化

| 论文环节 | 本次实现与边界 |
|---|---|
| 本地语言模型 | Llama3-8B替换为现有Qwen3-1.7B Q8_0；RTX 5060 Laptop 8GB，Vulkan后端，关闭原生thinking |
| Handler、Agent、Controller | 三种提示与上下文，均真实调用同一模型；调用顺序由Python固定 |
| 结构化推理与后处理 | 每阶段输出一句短依据；无开放工具探索循环；第三轮增加公共JSON约束和计划绑定，第四轮明确按决定分离写入通道，原论文未报告相同解码设置 |
| 短期与长期记忆 | 最近4轮、显式偏好、待澄清问题与规则表；段内连续、段间重置，没有学习用户偏好的训练 |
| 场景与持久规则 | 内置一个sleep场景；支持简单单条件事件规则，主动响应政策由提示预先给出 |
| 执行与回读 | 可重置内存家庭，严格检查并读取执行后状态；未接HA、MQTT或物理设备 |
| 评测 | 合成16段24轮，三组对照；开发后同题验证，未复现论文的18人问卷、5人用户实验和真实长期使用 |

## 7. 代码与证据入口

主代码放在[Harmony简版目录](../../harmony_lite_demo/)。[数据说明](../../harmony_lite_demo/data/episodes.中文.md)、[冻结方案](../../harmony_lite_demo/outputs/run_v4/plan.中文.md)、[结果汇总](../../harmony_lite_demo/outputs/run_v4/summary.中文.md)、[完成证据](../../harmony_lite_demo/outputs/run_v4/completed.中文.md)均保留。逐轮目录含raw_calls中的完整messages与响应，以及result中的执行前后状态；运行当时源码另存source_snapshot。

主线例子的[上一轮记偏好](../../harmony_lite_demo/outputs/run_v4/harmony/M01_1/result.中文.md)、[当前轮执行](../../harmony_lite_demo/outputs/run_v4/harmony/M01_2/result.中文.md)和[屏蔽记忆对照](../../harmony_lite_demo/outputs/run_v4/harmony_no_memory/M01_2/result.中文.md)可直接打开核查。本地模型服务在每轮实验结束后由finally停止，模型和原项目文件没有被改写。

```powershell
# 已有冻结数据可直接复跑，使用新目录名保护旧轨迹
python harmony_lite_demo/run_demo.py --run run_new

# 从既有run_v4刷新本篇配图与引用，保留已核验正文和分数
python harmony_lite_demo/make_report.py
```

## 8. 论文来源与本地版本

本地保存的是2025年8月11日修订的arXiv v2，共5页；与第7文档的MCP版HARMONY属于不同作者的独立工作。原独立版本说明已合并到这里，本篇前文记录已完成的简版复现。

| 项目 | 内容 |
|---|---|
| 标题 | Harmony: A Human-Aware, Responsive, Modular Assistant with a Locally Deployed Large Language Model |
| 作者 | Ziqi Yin、Mingxin Zhang、Daisuke Kawahara |
| arXiv | [2410.14252v2](https://arxiv.org/abs/2410.14252v2) |
| 首次提交／本地保存版本 | 2024年10月18日／2025年8月11日 |
| PDF来源 | [arxiv.org/pdf/2410.14252v2](https://arxiv.org/pdf/2410.14252v2) |
| 首页所列发表信息 | UbiComp Companion 2025，5页；DOI：[10.1145/3714394.3754356](https://doi.org/10.1145/3714394.3754356) |
| 本地原文 | [6_Harmony_arXiv-2410.14252v2_EN.pdf](论文原文/6_Harmony_arXiv-2410.14252v2_EN.pdf) |
| 可检索文本 | [6_Harmony_arXiv-2410.14252v2_EN.txt](论文原文/6_Harmony_arXiv-2410.14252v2_EN.txt) |
| 下载日期 | 2026年12月5日 |
| 文件大小 | 1,982,138字节 |
| SHA-256 | `6c33a05ed7018dec447ef0d126de5f9bd14445aadd9d0ddacda24aea0b09d8a4` |

TXT由PDF自动提取，双栏阅读顺序和公式可能不完整，引用和精读以PDF为准。
