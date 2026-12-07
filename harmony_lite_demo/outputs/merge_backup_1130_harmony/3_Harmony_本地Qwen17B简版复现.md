最后修改：2026-12-05 22:17（Asia/Shanghai）

# 3 Harmony：论文架构与本地Qwen1.7B端到端简版复现

本文对应5页的UbiComp Companion 2025论文Harmony。另有19页IEEE Access 2026的MCP版HARMONY，见[第4份论文说明](./4_HARMONY_MCP_论文说明.md)；两篇为不同作者的独立工作，本篇实验没有复现MCP版。

这次保留Harmony的核心思想：**用不同职责、提示和上下文组织同一个本地小模型，再将计划转换为设备命令，并把交互结果留作后续上下文。** DeepSeek只参与离线准备；在线使用本机Qwen3-1.7B Q8_0，关闭原生长思考，没有训练或微调。

本文先梳理论文三个模块，再用M01这段真实对话贯穿实现。①Message Handler、②Agent、③Controller在两部分中一一对应；④执行和⑤独立验收另外说明。主线例子是：先说“记住我喜欢客厅亮度37”，下一轮只说“调到我喜欢的亮度”，系统能否从记忆取出37并执行。

## 1. 先看论文架构：三个模块分别读什么、输出什么

依据[原文§3.2及图2](./1_Harmony_arXiv-2410.14252v2_EN.pdf)，论文把系统分为下面三部分。原模型是本地Llama3-8B；本次换成已有Qwen3-1.7B。宿主代码按固定顺序组织调用，同一个模型承担三个角色，不是训练三份独立权重，也没有复现自主工具调用循环。

### 1.1 ① Message Handler：先把原始消息解释成现实活动

![论文①消息处理模块](assets/3_Harmony_论文①消息理解_v1_20261205_214841_preview.png)

[打开SVG](assets/3_Harmony_论文①消息理解_v1_20261205_214841.svg)

Handler接收用户消息或传感器事件，结合与Agent共享的短期记忆评估紧急度、推断用户可能正在做什么，将解释送给Agent。例如早晨浴室检测到运动，可能对应晨间洗漱，而不只是一个孤立的布尔值变化。

### 1.2 ② Agent：结合设备、记忆决定行动或澄清

![论文②Agent规划模块](assets/3_Harmony_论文②动作规划_v1_20261205_214841_preview.png)

[打开SVG](assets/3_Harmony_论文②动作规划_v1_20261205_214841.svg)

Agent检查需求是否可行，决定更新记忆、执行场景或控制设备；需要长期生效的要求可存为规则。它还会保留交互摘要供后续使用。论文图中包含长短期记忆和澄清环节，但没有给出完整数据库结构、淘汰策略或每个提示词。本次选择下面明确列出的简单实现。

### 1.3 ③ Controller：把计划变成平台命令

![论文③Controller命令转换模块](assets/3_Harmony_论文③命令转换_v1_20261205_214841_preview.png)

[打开SVG](assets/3_Harmony_论文③命令转换_v1_20261205_214841.svg)

Controller结合模型与规则解析，将计划绑定到具体房间和设备，转换为JSON命令。原文后续将命令交给家庭自动化平台；我们交给可重置的内存家庭执行器。**本次没有连接真实HA或SimuHome，后文统一称“模拟家庭执行后设备状态”。**

## 2. 再准备我们的家庭、数据与三个对照

### 2.1 家庭环境与谁负责出题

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

### 2.2 三个模式怎样比较

| 模式 | 模型拿到的材料与流程 |
|---|---|
| flat：单次直接提示 | 一次Qwen调用，读取事件、完整家庭与当前记忆，直接输出最终命令 |
| harmony：三模块 | Handler解释；Agent结合记忆与匹配规则规划；Controller转换，规则解析绑定，随后执行 |
| harmony_no_memory | 沿用三模块流程，但每次输入中的recent、preferences、rules、pending均为空；真实设备当前状态继续保留 |

三组共用同一模型、temperature=0、seed=42、公开接口和独立预期。最终第四轮均使用公共JSON结构约束，约束枚举包含全家设备和全部合法字段，不按题目筛出正确实体，也没有填写37或73等答案。flat是本次工程对照，**没有声称等同论文Sasha基线**。

### 2.3 首轮开发问题与最后采用的简化

最初Controller会抄写提示里的具体样例，Agent也会遗漏plan；移除样例后，缺失动作数组仍很明显。因此完整保留run_v1、run_v2、run_v3，第三轮统一增加JSON结构约束，Controller再按Agent明确给出的room/kind/field/value做唯一绑定。若LLM转换结果与规则绑定不同，保留两份并采用规则结果；规则绑定不读取用户原句或独立预期，也不会修正Agent自己填错的房间、布尔值或温度。第四轮又修正决定类型与设备写入通道的边界：只有act才执行plan，其余决定各自处理记忆、规则或澄清，不写设备。原始多余计划仍完整保留。

这是工程调试后的同题验证，已有开发集信息影响提示设计；**这些24轮不能再当成未经调参的独立测试集，更不能拿分数证明复现了原论文性能。** 本次目的在于验证组件能否连接、状态如何流转，以及仍会在哪一步失败。

## 3. 用M01逐模块看实际执行

### 3.1 先有上一轮：明确记住37，当前设备不动

M01第一轮原句为“记住：我喜欢客厅灯的亮度是37，现在别调灯。”。题目独立预期是登记`living.brightness=37`，不操作灯。该轮真实输出节选如下：

```json
{
  "agent_raw": {
    "decision": "remember",
    "preference": {
      "room": "living",
      "field": "brightness",
      "value": 37
    },
    "plan": [
      {
        "room": "living",
        "kind": "light",
        "field": "brightness",
        "value": 37
      }
    ]
  },
  "execution": {
    "valid": true,
    "commands": [],
    "decision": "remember"
  }
}
```

这一轮Agent虽然选择remember，原始plan仍附带调亮度动作；宿主按决定类型阻止设备写入，只保存偏好。此处成功包括状态机约束的作用，不能算模型原始输出完全正确。

写入后偏好实际为`{"living.brightness": 37}`，验收通过。宿主把事件、模型短依据和执行结果写进最近4轮记录；偏好独立放进preferences，规则放进rules，待澄清原句放进pending。它是外部JSON记忆，没有更新模型权重，也没有长期偏好学习训练。

### 3.2 ① Handler：当前原句不含37

![M01的①Handler输入输出](assets/3_Harmony_实例①消息理解_v1_20261205_214841_preview.png)

[打开SVG](assets/3_Harmony_实例①消息理解_v1_20261205_214841.svg)

第二轮实际原句为“把客厅灯调到我喜欢的亮度，只改亮度。”。灯当前亮度50；模型输入中有已登记偏好和近期交互。Handler真实输出为：

```json
{
  "urgency": "normal",
  "situation": "用户要求将客厅灯调到喜欢的亮度，只改亮度。",
  "request": "把客厅灯调到我喜欢的亮度，只改亮度。",
  "needs_clarification": false
}
```

本实现为简化上下文传递，将家庭和当前记忆一起提供给Handler，比论文明确强调的共享短期记忆范围更宽。Handler负责解释，不执行设备命令。

### 3.3 ② Agent：读取偏好后形成动作计划

![M01的②Agent读取偏好与规划](assets/3_Harmony_实例②动作规划_v1_20261205_214841_preview.png)

[打开SVG](assets/3_Harmony_实例②动作规划_v1_20261205_214841.svg)

Agent接收原事件、Handler解释、当前家庭、记忆和按事件匹配的已存规则，输出决定和计划。实际输出为：

```json
{
  "decision": "act",
  "reason": "用户明确要求将客厅灯调到喜欢的亮度，且只改亮度。",
  "preference": {
    "room": "living",
    "field": "brightness",
    "value": 37
  },
  "rule": null,
  "question": "",
  "plan": [
    {
      "room": "living",
      "kind": "light",
      "field": "brightness",
      "value": 37
    }
  ]
}
```

这里的数字只能来自用户给出的上下文或已存偏好。题目独立预期存在评分文件中，`pipeline.solve()`没有接收它，也没有读取题目编号。本例的plan再交给Controller。

### 3.4 ③ Controller与④执行：区分模型输出和规则解析

![M01的③Controller与执行结果](assets/3_Harmony_实例③命令转换_v1_20261205_214841_preview.png)

[打开SVG](assets/3_Harmony_实例③命令转换_v1_20261205_214841.svg)

Controller也真实调用同一个Qwen。它接收Agent计划与设备目录，将房间、类别绑定为实体ID。原始输出与规则绑定结果如下：

```json
{
  "controller": {
    "commands": [
      {
        "device": "living.light",
        "field": "brightness",
        "value": 37
      },
      {
        "device": "bedroom.light",
        "field": "brightness",
        "value": 37
      },
      {
        "device": "bathroom.light",
        "field": "brightness",
        "value": 37
      },
      {
        "device": "bedroom.ac",
        "field": "power",
        "value": true
      },
      {
        "device": "living.curtain",
        "field": "position",
        "value": 37
      }
    ]
  },
  "postprocess": {
    "raw_commands": [
      {
        "device": "living.light",
        "field": "brightness",
        "value": 37
      },
      {
        "device": "bedroom.light",
        "field": "brightness",
        "value": 37
      },
      {
        "device": "bathroom.light",
        "field": "brightness",
        "value": 37
      },
      {
        "device": "bedroom.ac",
        "field": "power",
        "value": true
      },
      {
        "device": "living.curtain",
        "field": "position",
        "value": 37
      }
    ],
    "compiled_commands": [
      {
        "device": "living.light",
        "field": "brightness",
        "value": 37
      }
    ],
    "repaired": true,
    "decision_gate": false
  }
}
```

本例执行结果为`{"valid": true, "commands": [{"device": "living.light", "field": "brightness", "value": 37}], "decision": "act"}`，客厅灯实际亮度从50变为37。模型输出、宿主绑定和实际状态在轨迹中分别保存，不能把规则解析修复说成模型自己一次就答对。

另一个实际主动响应例子为`S01`：“早晨有人进浴室，检测到运动。”。它没有用户开灯命令，事件交给三模块后输出`[{"device": "bathroom.light", "field": "power", "value": true}]`，独立验收通过。这个行为受提示中预先给出的主动响应政策约束，不能据此认为模型自主学会了任意家庭常识。

### 3.5 屏蔽记忆后，同一轮会怎样

同题在harmony_no_memory中，第一轮仍可登记偏好，但后续模型输入被屏蔽，不再提供该偏好、近期对话或pending。第二轮实际输出为：

```json
{
  "decision": "act",
  "reason": "用户要求调整客厅灯的亮度，仅修改亮度。",
  "preference": null,
  "rule": null,
  "question": "",
  "commands": [
    {
      "device": "living.light",
      "field": "brightness",
      "value": 50
    }
  ]
}
```

该轮验收失败，实际亮度为50。这项干预检查的是外部上下文是否有用，不是比较模型开关原生thinking。

## 4. ⑤独立验收：题目预期与实际执行状态比较

![④执行和⑤独立验收分开讲解](assets/3_Harmony_④⑤独立验收_v1_20261205_214841_preview.png)

[打开SVG](assets/3_Harmony_④⑤独立验收_v1_20261205_214841.svg)

出题时已确定M01第二轮只应修改`living.light.brightness=37`，其余设备字段保持原值。评分器在所有模型调用和执行结束后读取这份预期，比较决定类型、动作列表、参数类型、全部设备最终状态及必要的记忆写入。动作采用严格清单匹配：即使某字段原本已经达到目标，遗漏题面要求的动作仍会失败；本轮没有判定所有等价动作实现。

因此这里既检查“输出能否执行”，也检查“执行是否符合我们冻结的题意”。这些预期由本次人工程序规格确定，未通过真实用户研究验证。接口检查通过不能替代题意验收；反过来，题意验收通过也只代表这些合成任务满足了当前规格。

执行器先完整检查设备、字段和类型范围，再原子提交，整批拒绝非法输出。独立契约检查涵盖非法实体拒绝、布尔类型、越界、段间记忆隔离、设备重置和计划绑定。每轮只有一次语义作答机会，失败不会把评分答案回传纠正。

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

# 从已完成的run_v4重新生成说明与新版本配图
python harmony_lite_demo/make_report.py
```
