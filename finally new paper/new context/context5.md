# context5：HA 多插件建模、SmartThings/MCP 与规则基准

最后修改：2026-11-24 23:04（Asia/Shanghai）

本文件接续 `context1.md`～`context4.md`，记录 2026-11-21 至 11-24 新形成、且此前 context 尚未覆盖的内容。`context4` 的主线是 DSH 与端侧 Agent Harness；本文件回到智能家居论文主线，整理 Home Assistant（下文简称 HA）多插件语义、SmartThings 虚拟设备、两套 MCP 的真实接口、冰箱跨插件建模、SMH-Bench 与 HomeGenii 的规则任务，以及当前论文三创新点和范围边界。详细证据分别保存在 `finally new paper\1024` 与 `finally new paper\1124`。

```text
工作目录      D:\D_coderesource\simuhome
本轮跨度      2026-11-21 ~ 2026-11-24
主输出目录    finally new paper\1024
              finally new paper\1124
              finally new paper\new context
当前仓库      https://github.com/juezhan340/simuhome
当前分支      main
```

## 0 一分钟结论

```text
HA 建模
  一个 HA Core 实例通常对应一个家庭部署
  Config Entry → Device → Entity 描述接入、整机和功能面
  State Machine 与 Service Registry 是该家庭实例内的全局运行表
  State 保存当前主值，attributes 保存同一 Entity 的附加当前信息
  Service 才是动作入口；attributes 不承担“设备是否可改”的定义
  房间由 Area Registry、Device Registry 和 Entity Registry 维护

SmartThings
  当前官方 Cloud 集成路线已经跑通
  5 台云端虚拟设备进入 HA，共 28 条 Entity
  SmartThings 原始结构是 Device → Component → Capability
  Capability 下同时定义 Attribute 与 Command
  CLI 负责创建和调试，持续运行由官方集成、独立 Bridge 或自定义集成承担

MCP
  官方 HA MCP 暴露 12 Tools、1 Prompt、1 Resource
  高星社区 ha-mcp 暴露 77 Tools、0 Prompts、17 Resources
  两套 MCP 都建立在 HA Entity、State、Service 之上
  两套 MCP 都不会直接暴露 SmartThings Component/Capability 原始树

冰箱与插件
  SmartThings 当前冰箱 16 条 Entity，小米冰箱 12 条 Entity
  七类插件都能反推部分控制结构，不能据此宣称都能直接本地模拟
  冰箱作为复杂家电纵向案例，不承担最终 Benchmark 的全部广度

规则任务
  SMH-Bench 只有 TC4 是持久自动化规则任务，共 150 条
  HomeGenii 的核心是 RAG + 代码生成 + Schema/测试验证
  两者任务表示和准确率口径不同，不能直接横比

论文边界
  多插件用于证明统一语义接口的跨厂商稳定性
  最终广度由轻量训练环境覆盖
  真实 HA 用代表性设备验证迁移与执行回读
  不要求论文开始前把二三十个插件全部端到端并进主系统
```

## 1 HA 与 SmartThings 怎样建模

### 1.1 HA Core、注册表和运行表

HA 的静态身份与动态运行应分开理解。一个 HA Core 实例通常对应一个家庭或一个统一管理的站点；本文所说的“全局”只是该家庭实例内部全局，不跨不同家庭汇总。

```text
Home Assistant Core 实例：一个家庭部署
├─ 接入与身份平面
│  ├─ Config Entry [1..N]
│  │  └─ 一次插件接入或配置实例
│  ├─ Device Registry [0..N]
│  │  ├─ device_id
│  │  ├─ manufacturer / model / identifiers
│  │  └─ area_id
│  ├─ Entity Registry [0..N]
│  │  ├─ entity_id
│  │  ├─ device_id
│  │  ├─ domain
│  │  └─ area_id（可选）
│  └─ Area / Floor Registry
│     └─ 房间、楼层及归属关系
│
└─ 运行时平面
   ├─ State Machine [本实例 1 个]
   │  └─ entity_id → 当前 State
   └─ Service Registry [本实例 1 个]
      └─ domain + service → 全局处理函数
```

上述结构不能画成 `Core → State Machine → 某台设备`，也不能画成 `Core → Device Registry → Entity Registry → 所有 State`。State Machine 和 Service Registry 与身份注册表平行存在，通过 ID 和 domain 建立关联：

```text
Config Entry 1 ──接入范围──► Device 0..N
Device 1       ──功能面────► Entity 0..N
Entity         ──当前值────► State 0..1
Entity.domain  ──动作命名空间──► Service Registry 中的 domain

number.set_value
├─ 是 Service Registry 中的一份全局动作定义
├─ 通过 target.entity_id 选择一个或多个 Entity
└─ 再进入具体插件的处理函数
```

一台设备有两个 Entity，就会在 State Machine 中出现两条独立记录。`number.set_value` 不会为每台设备复制一份，而是所有 `number` Entity 共用一个动作定义。因此“HA 把设备合并到全局表”准确含义是统一索引和统一入口，数据仍按 `entity_id` 分开保存。

### 1.2 State、attributes、Service 的区别

每个活动 Entity 最多有一个当前 State 快照。`state` 是主业务值，`attributes` 是同一 Entity 的附加当前信息，可以包含范围、步长、单位、枚举选项、业务标签或设备附加状态。

```text
Entity: number.fridge_cooler_target_temperature
├─ State
│  └─ state = 5
└─ Attributes
   ├─ min = 1
   ├─ max = 7
   ├─ step = 1
   └─ unit_of_measurement = °C
```

`attributes` 不是动作入口，也不是“可改字段清单”。一个属性可以只用于展示、约束或诊断；设备能否被修改，要看 Entity 所属 domain 是否提供 Service，以及插件处理函数是否支持该动作。当前值、可设置范围和可执行动作三者不能混为一谈。

### 1.3 房间与设备的绑定

State Machine 和 Service Registry 不保存房间字段。房间关系由 Registry 维护，查询和控制时再通过 ID 解析。

```text
Floor Registry
└─ Floor

Area Registry
└─ Area
   └─ floor_id → Floor

Device Registry
└─ Device
   └─ area_id → Area

Entity Registry
└─ Entity
   ├─ device_id → Device
   └─ area_id → Area（可选）
```

有效房间按以下顺序确定：

```text
Entity.area_id 有值
└─ 使用 Entity 自己的 Area

Entity.area_id 为空，但 device_id 有值
└─ 使用所属 Device 的 area_id

Entity 没有 area_id，也没有 device_id
└─ 当前无法确定房间
```

按房间执行 Service 时，HA 的目标解析层先根据 `target.area_id` 展开 Entity，再按 domain 和设备能力过滤，最后交给全局 Service Registry 的对应处理函数。MCP 侧如要做房间绑定，应读取并保留这层关系；从 Entity 名称中出现 “Kitchen” 等词不能直接推断房间。

当前实测中，`SimuHome Kitchen Refrigerator` 的 Device `area_id` 指向 `Living room`，其 SmartThings Entity 的 `area_id` 为空，因此这些 Entity 通过 Device 继承到 `Living room`。这是一个真实例子：名称和有效房间可能不一致，必须按 Registry 关系解析。

### 1.4 SmartThings 的原始层级

SmartThings 原始模型与 HA 不同：

```text
Location
└─ Device
   ├─ Device Profile
   └─ Component
      └─ Capability
         ├─ Attribute
         └─ Command
```

冰箱可以包含 `main`、`cooler`、`freezer`、`icemaker` 等 Component。冷藏室目标温度落在 `cooler` 下，Capability 可以定义为 `thermostatCoolingSetpoint`，其中 Attribute 保存当前设定值和范围，Command 提供 `setCoolingSetpoint`。

SmartThings 集成把这些 Component/Capability 转换成 HA Entity 后，HA 运行面就只表现为 Entity 的 State 和 attributes，以及对应 domain 的 Service。SmartThings 原始层级仍属于插件来源信息，不会原样出现在 State Machine 或 MCP 工具参数中。

## 2 SmartThings 虚拟设备与 HA 接入

### 2.1 当前已跑通的官方路线

```text
SmartThings CLI
→ 创建云端虚拟设备
→ SmartThings Cloud
→ HA 官方 smartthings 集成
→ HA Entity
→ Dashboard / MCP / Service 调用
```

当前已创建 5 台设备：冰箱、空调、洗衣机、烘干机和洗碗机。进入 HA 后共 28 条 Entity，其中冰箱 16 条，覆盖目标温度、当前温度、门状态、制冰机和功率能耗。

SmartThings CLI 是创建和调试入口，持续运行并不依赖 CLI 进程。底层调用走 SmartThings API/Cloud，与 HA 官方集成属于同一生态链路。

### 2.2 三条解耦路线

现有 C-Home/SimuHome MQTT 路径保持不变，只作为工程方法参照。新的 SmartThings 路径不与其共享进程、Broker、Topic、状态真值或 Dashboard。

| 路线 | 设备创建 | 运行链路 | 定位 |
|---|---|---|---|
| 1 官方 Cloud 集成 | SmartThings CLI 创建云端虚拟设备 | SmartThings Cloud → HA `smartthings` | 已跑通，商业生态基线 |
| 2 独立 MQTT Bridge | 同样使用 SmartThings CLI 与 Cloud | Bridge → 独立 Broker → HA MQTT | 可控制映射粒度，适合作为对照实现 |
| 3 自定义 HA 集成 | 同样使用 SmartThings CLI 与 Cloud | `custom_components.smartthings_bridge` | 自定义程度最高，维护成本最大 |

三条路线可以统一 Trace 字段、评价指标和 MCP 上层命令，但设备实例和运行状态必须分开。路线 2 与路线 3 当前只是可行方案，尚未完成工程实现。

### 2.3 设备规模、代理与品牌边界

SmartThings 公开资料包含不同口径，不能把几个数字直接相加或混用：

| 统计对象 | 数量 | 含义 |
|---|---:|---|
| CLI 标准虚拟设备原型 | 17 种 | 可以直接创建的快捷类型 |
| SmartThings 标准 Capability | 338 种 | 可用于组合自定义设备的通用能力 |
| Profile 设备类别 | 63 类 | 冰箱、空调、洗衣机、灯具、门锁等大类 |
| 公开 Edge Device Profile | 913 个 | 可研究的 Profile 文件，非全部已验证 |
| Fingerprint 条目 | 2546 条 | Zigbee、Z-Wave、Matter 等设备识别规则 |
| 唯一设备标签 | 1451 个 | 具体设备名称或型号变体，不能等同于 1451 个品牌 |
| Matter Vendor ID | 78 个 | Matter 厂商编号，不覆盖全部协议厂商 |

论文可以概括为“覆盖约 63 类设备和多种公开设备能力组合，并用少数代表性设备完成实际接入”。不能写成“公开支持 1451 个品牌型号”。虚拟设备可以复用某类 Capability，但不会自动获得某个真实品牌身份；品牌映射只在公开 Fingerprint 覆盖具体型号时成立。

当前 SmartThings Cloud 调用需要稳定外网。代理开启时，CLI 连续读取设备状态以及开关冰箱制冰机均正常；代理关闭后可能连接变慢或失败。已经建立的 Cloud Push 可能继续工作，但长期实验应给 HA 容器单独配置 `HTTP_PROXY`、`HTTPS_PROXY` 和 `NO_PROXY`。

## 3 两套 MCP 的真实接口面

本轮对同一套真实 HA 做了只读接口实测。测试期间没有控制或修改设备。

```text
HA 2026.6.4
├─ Entity 86
├─ Service 244
├─ Area 5
├─ SmartThings：5 Device / 28 Entity
├─ Xiaomi Home：1 Device / 12 Entity
├─ MQTT/SimuHome：16 Device / 25 Entity
└─ hOn：当前没有配置项，未接入
```

| 维度 | 官方 HA MCP | homeassistant-ai/ha-mcp |
|---|---|---|
| 接入方式 | `http://127.0.0.1:8123/api/mcp` | 本地源码 + stdio |
| 版本 | 当前 HA 内置 `mcp_server` | 9.2.0，commit `7b50b56139f42c8813f26d555c88e84efd0fa7b2` |
| Tool | 12 | 77 |
| Prompt | 1 个 Assist Prompt | 0 |
| Resource | 1 个实时上下文快照 | 17 个 HA 最佳实践 Resource |
| 核心抽象 | Assist intent、设备名、Area、Floor、Domain | Entity、State、Registry、Service |
| 控制方式 | `HassTurnOn` 等意图工具 | `ha_call_service` 与批量控制 |
| 上下文压力 | 小 | 大，完整 schema 对端侧小模型明显偏重 |

两套 MCP 的共同路径可以压成：

```text
SmartThings / Xiaomi Home 插件语义
→ HA Entity
→ Entity Registry + State Machine + Service Registry
├─ 官方 MCP：Assist intent → HA
└─ 社区 MCP：Entity/State/Service Tool → HA
```

官方 MCP 适合作为真实助手接口基线，社区 MCP 适合做 HA 全量接口普查。二者都不能替代论文中的 Canonical Capability 层；后续 MCP 应保持小接口面，并把厂商差异留在 Adapter。

社区 MCP 源码位于 `mcp_external_sources\homeassistant-ai-ha-mcp`。本机 HA 长期令牌只保存在被忽略的 `_secrets\ha_token.txt`，不得提交或写入文档。

## 4 冰箱与七类插件的功能面

当前真实接入中已经有两类冰箱：

```text
SmartThings 冰箱
├─ 16 条 Entity
├─ 冷藏／冷冻目标温度
├─ 当前温度与门状态
└─ 制冰机、功率与能耗

小米对开门冰箱
├─ 型号 midjd6.fridge.6101
├─ 12 条 Entity
├─ 冷藏／冷冻当前温度与目标温度
└─ 模式、故障、门未关、压缩机、环境温度等
```

七类插件对冰箱的接线方式不同：

| 插件 | 冰箱来源 | 映射方式 | 功能面特点 |
|---|---|---|---|
| SmartThings | Component + Capability | Capability → HA Entity | 多温区、门、制冰等高复用 |
| Xiaomi Home | 运行时 MIoT-SPEC | Property/Action → HA Entity | 四层规格完整，依赖账号与云端 Spec |
| Midea AC LAN | 设备类型 `0xCA` | 固定 Entity Description | 静态属性到 Entity 映射最完整 |
| Tuya Core | `DPCode` 与产品类别 | 运行时动态生成 | 不同产品差异大，数量不能脱离型号确定 |
| hOn | `REF` Fridge 模板 | 温区和型号模板 | 依赖设备数字模型与云 |
| Home Connect | 云端 Setting/Status | 温区、门、模式描述 | 多温区、多门与模式扩展 |
| LG ThinQ | `DeviceType.REFRIGERATOR` | 固定描述表再按能力过滤 | 模板较完整，普通冰箱最多约 16 条描述 |

这些差异最终可以归并为一组 Canonical Capability：

```text
read
├─ current_temperature[zone]
├─ door_state[door]
├─ target_temperature[zone]
├─ operation_mode
├─ fault_state
├─ energy
└─ filter_status

write
├─ set_target_temperature[zone]
├─ set_operation_mode
├─ set_ice_maker
├─ set_super_cool
├─ set_super_freeze
└─ set_energy_mode
```

必须先保存“Canonical Capability → 实际 Entity”的设备级绑定，再判断某台冰箱有哪些温区、门和执行能力。不能仅靠 Entity 名称推断冰箱结构，也不能假定所有插件的目标温度都是 `number`。

小米、美的、海尔的现有插件都不适合直接充当本地虚拟设备。插件源码和运行时模型可以反推功能面，真正模拟时应另做 Adapter，再选择 MQTT 或自定义 HA 集成接入。美的静态协议映射最适合独立模拟，小米 MIoT-SPEC 最适合做四层语义提取，海尔数字模型信息完整但复制整段云的代价最高。

## 5 规则任务：SMH-Bench 与 HomeGenii

### 5.1 SMH-Bench 的 TC4

SMH-Bench 中真正对应持久自动化规则的是 TC4 `Automated Task Scheduling`，共 150 条，分为时间触发、状态触发、时间加状态三类，各 50 条。EIA 模式下模型主要通过 `query_device`、`control_device`、`create_automation` 操作环境，最终提交固定结构：

```json
{
  "conditions": {
    "time_cron": "Quartz Cron 或 null",
    "state_expr": "device('id').属性 > 阈值 或 null"
  },
  "actions": [
    {
      "did": "设备 ID",
      "locator": "服务名",
      "arguments": {}
    }
  ]
}
```

评测要求触发器、动作、最终状态和无关设备保持全部正确。13 组模型/模式结果为 EIA `21.3%～69.3%`、均值 `49.80%`，DR `24.0%～70.7%`、均值 `52.21%`。最高结果分别是 Qwen3.5-397B 的 EIA `69.3%` 和 Gemini-3.1-Pro 的 DR `70.7%`。

SMH-Bench 论文仍标注 `Data and Code: Coming soon.`，当前没有可运行的开源实现。

### 5.2 HomeGenii 的增强 TAP

普通 TAP 只有 `IF trigger THEN action`。HomeGenii 在两者之间加入脚本，使规则可以包含变量、条件、循环、计算、设备集合和外部 API。

HomeGenii 的真实部署结构如下：

```text
用户 Web：Vue 3 + Spring Boot
→ 树莓派 5
   ├─ 收集请求和家庭上下文
   ├─ 转发私有云
   └─ 运行 Home Assistant
→ 私有云
   ├─ 专家规则库
   ├─ CodeT5 检索
   ├─ Prompt 构建
   └─ Schema 校验
→ 用户确认
→ HA automation
```

最终生成的是 HA `automation`，触发后调用 `python_script`。测试家庭中有 SmartThings Hub、插座和门传感器，但论文没有明确说明使用哪个 SmartThings HA 插件，因此只能确认执行后端是 HA，不能进一步断言插件版本或接入细节。

增强 TAP 准确率如下：

| 生成模型 | Home1 | Home2 | Home3 | Home4 |
|---|---:|---:|---:|---:|
| ChatGPT-5 | 81.19% | 80.59% | 78.22% | 79.80% |
| Gemini-2.5 Pro | 84.75% | 84.36% | 82.18% | 83.37% |
| DeepSeek-R1 | 80.20% | 78.22% | 77.23% | 80.20% |

SMH-Bench 与 HomeGenii 的核心差异是：

```text
SMH-Bench
├─ 固定规则 schema
├─ 本质上是受约束填槽
├─ 动作需要逐台设备显式展开
└─ 验证触发器和最终环境状态

HomeGenii
├─ RAG 检索专家规则与家庭上下文
├─ LLM 生成目标平台代码
├─ 可表达变量、循环、计算与 API
└─ 验证 Schema、单元测试和沙箱执行
```

HomeGenii 的约 84% 与 SMH-Bench 的 TC4 成功率口径不同，不能拿两个百分比直接判断哪个方法更强。HomeGenii 代码公开于 `https://github.com/universeMorn/HomeGenii`。

## 6 当前论文主线与范围

### 6.1 三项创新点

当前最新口径已经收紧为三项彼此依赖的贡献：

```text
1. 双后端共享统一语义接口
   轻量训练环境：合成数据、快速训练与验证
   HA 真实部署：真实插件、Service 调用、状态回读与迁移验证

2. 环境驱动课程训练
   课程学习 → SFT → 强化学习
   用可执行环境逐步增加任务与环境难度

3. 端侧推理优化
   Speculative Decoding + Constrained Decoding
   在手机端时延、内存和工具参数合法性约束下完成闭环
```

三层共同回答一个实际问题：端侧小模型怎样在有限预算下可靠完成复杂家庭任务，并把训练环境中的能力迁移到真实 HA。

### 6.2 多插件为什么必须保留

现有智能家居 Benchmark 通常围绕单一协议、Matter Cluster、论文自建 API 或控制沙箱组织设备，模型接口与某个环境紧密绑定。本文保留 Home Assistant 多插件语义，是为了证明模型看到的是稳定的 Canonical Capability/MCP 接口，而不是某一家厂商字段或某一种模拟器方法。

```text
现有环境
一种协议或自建动作空间
→ 模型绑定该 API

本文语义路线
不同公开 HA 插件
→ 不同 Entity / State / Service
→ Canonical Capability
→ 稳定 MCP Action
→ 同一模型面对多个厂商与设备类型
```

多插件的论文作用是为泛化提供生态证据，并验证新增厂商主要通过扩展 Adapter 映射接入。底层账号、云协议、私有报文和所有插件的逐项操作流程属于工程附录，不应占据论文主结构。

### 6.3 当前范围边界

```text
冰箱
└─ 复杂家电的纵向案例，用来验证温区、门、模式、约束和状态回读

SMH-Bench TC4
└─ 规则任务与准确率的主要参考

HomeGenii
└─ 增强 TAP、脚本生成与 RAG 验证的主要参考

轻量训练环境
└─ 覆盖几十类家电和多设备家庭任务，承担 Benchmark 广度

真实 HA
└─ 用代表性插件和代表性设备验证语义迁移、执行和回读

二三十个插件
└─ 用于语义覆盖和代表性分析，不要求论文开始前全部完成端到端工程接入
```

公共能力面应保持稳定，长尾或品牌特有功能作为可选 Capability 与 Adapter 扩展。这样既保留 Home Assistant 真实生态，又避免把论文退化成插件兼容工程清单。

## 7 当前状态与下一次接续入口

本轮已经形成的文档：

| 文件 | 内容 |
|---|---|
| `finally new paper\1024\L4_HomeAssistant与本地插件冰箱建模_v8_20261121.md` | HA 建模、插件路线与冰箱 Entity 总览 |
| `finally new paper\1024\L5_SmartThings本地源码与HA统一模拟可行性.md` | SmartThings SDK、CLI、Edge Driver 与本地 CAS 可行性 |
| `finally new paper\1024\L6_SmartThings接入HomeAssistant的三种解耦路径.md` | 官方集成、独立 MQTT Bridge、自定义集成三条路线 |
| `finally new paper\1024\L7_SmartThings虚拟设备目录与网络可用性.md` | 设备类别、Profile、Capability、Fingerprint 与代理 |
| `finally new paper\1024\L8_小米美的海尔插件本地模拟与功能面反推.md` | 三家国内厂商与 HA 插件语义 |
| `finally new paper\1024\L9_公开插件语义提取与适配的论文表述.md` | 三层语义转换、泛化论证与论措辞 |
| `finally new paper\1124\01_SmartThings虚拟设备功能面梳理.md` | CLI 已注册设备、Component、Capability 与 Command |
| `finally new paper\1124\02_HomeAssistant与SmartThings设备建模对照.md` | HA 与 SmartThings 的层级、基数和房间绑定 |
| `finally new paper\1124\03_官方MCP与高星社区MCP真实HA接口实测.md` | 两套 MCP 的真实工具面、资源和差异 |
| `finally new paper\1124\04_七类插件冰箱Entity建模扫描.md` | 七类插件冰箱 Entity 与 Canonical Capability |
| `finally new paper\1124\05_SMH-Bench自动化规则与TAP对比.md` | TC4、HomeGenii、模型成绩和规则表示 |

当前尚未完成：

```text
SmartThings 路线 2 的独立 MQTT Bridge 原型
SmartThings 路线 3 的 custom component 原型
当前真实设备的 Canonical Capability 绑定表
小接口面 Capability MCP 的正式实现与状态回读
轻量训练环境的任务族、课程难度和最终设备类别配额
SMH-Bench 规则任务在本文环境中的对应建模
HA 容器的长期 HTTP_PROXY / HTTPS_PROXY 配置
最终论文中的多插件覆盖表与代表性迁移实验矩阵
```

下一次新对话优先读取本文件，再按问题进入：

```text
论文结构、创新点与泛化表述  → L9 + 本文件第 6 节
HA / SmartThings 层级与房间  → 1124\02
MCP 实际接口与差异          → 1124\03
冰箱跨插件功能面            → 1124\04 + L8
规则任务与 HomeGenii        → 1124\05
三条 SmartThings 接入路线   → L6 + L7
```
