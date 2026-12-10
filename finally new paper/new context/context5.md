# context5：HA 多插件建模、SmartThings/MCP 与规则基准

最后修改：2026-12-08 19:21（Asia/Shanghai）

本文件接续 `context1.md`～`context4.md`，记录 2026-11-21 至 11-24 新形成、且此前 context 尚未覆盖的内容。`context4` 的主线是 DSH 与端侧 Agent Harness；本文件回到智能家居论文主线，整理 Home Assistant（下文简称 HA）多插件语义、SmartThings 虚拟设备、两套 MCP 的真实接口、冰箱跨插件建模、SMH-Bench 与 HomeGenii 的规则任务，以及当前论文三创新点和范围边界。详细证据分别保存在 `finally new paper\1024` 与 `finally new paper\1124`。

**接续提示：研究主线见第6节，研究诉求与路由设想见第8.1节；最新实验概况见第9节。第8、9节的复现过程已精简，详细证据按链接查阅；早期状态按日期理解，不能覆盖后续进展。**

```text
工作目录      D:\D_coderesource\simuhome
记录跨度      2026-11-21 ~ 2026-12-08（最新补记见第9节）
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

## 8 2026-11-25～11-28 补记：研究主线、HomeGenii 复现与模型评测

### 8.1 研究诉求与已有调研入口

用户关注的是**丰富任务能力与端侧响应速度同时成立**：手机和 Jetson 上的小模型既要处理多指令、模糊意图、规则生成等不同任务，也要在可接受时间内完成。用户提出快速任务约 3 秒内、较慢任务约 10 秒内，属于本项目的目标判断，尚不能当作普适的人因阈值。用户曾提及骁龙 8 Elite Gen 5 的 GPU/NPU 与 Jetson 实验；具体型号、配置和历史时延应回查原记录，不能用此次笔记本 GPU 结果替代，也不要直接把口述的“2B 要七八秒”写成已核验的统一结论。

论文定位按 IMWUT/UbiComp 的系统与交互问题展开。用户不要求每个部件都是新的 AI 算法，更在意场景问题是否成立、成熟方法如何组合、完整系统是否有证据。多品牌插件兼容逐步退居真实场景验证；统一语义仍有作用：同一 MCP 语义分别连接真实 HA 与虚拟训练环境，支持合成数据、训练、评测和迁移。Harness 的档位切换、针对小模型的数据/SFT/RL、推理加速与约束解码是相互配合的候选路线；尚未完成最终论文贡献定稿。Spark/DSpark 之类加速设想也不能写成已经实现。

目前讨论过两种模式：短提示、少量设备查询/控制工具、关闭 thinking 的快速模式；开启 thinking，并提供规则查询、RAG/read 等额外上下文和工具的较慢模式。路由可以综合任务、时限、风险和所需上下文，不宜机械等同于“简单/复杂”。研究过外置轻量文本分类器、复用 Qwen 主干隐藏状态增加分类头，以及训练模型自行选择思考等方案；**目前只有调研与结构讲解，没有完成可部署的两模式路由器及其实验**。用户特别关注文字输入如何二分类、复用哪一层、训练样本和具体改动，后续解释应围绕实例。

`finally new paper/1124` 下新增的研究文档如下，注意它们与 `deploy` 下同编号文档是两套目录。

| 文档 | 接续用途 |
|---|---|
| `06_智能家居与通用端侧Agent的自适应推理与Harness调研.md` | 智能家居与通用端侧两类相关工作；逐篇按“问题”“方案”分行介绍 |
| `07_联网补充论文清单与下载链接.md` | 外部论文与下载入口；下载状态以文件和该清单为准 |
| `08_端侧智能家居Harness的创新性与研究价值判断.md` | 任务广度、端侧可行性和创新判断 |
| `09_两模式端侧Agent的切换机制与实现选择.md` | 路由机制及论文依据；已有多轮调整的图 |
| `10_文字指令二分类与Qwen0.6B主干复用讲解.md` | 外接文字分类器、复用模型主干、结构与训练例子 |
| `11_智能家居智能体论文的问题方案与选题新意梳理.md` | 智能家居论文的问题、模块和横向 SVG 梳理 |
| `12_基于统一语义与端侧Harness的十个论文切入点.md` | 围绕既有积累的十个候选方向 |
| `13_组合B的论文切入点与Introduction写法.md` | 保留已有论文引言分析，后接候选切入点；用户不需要完整新引言 |
| `14_二十个近期研究方向与端侧智能家居研究的结合.md` | 二十个研究概念及与本项目的关系 |
| `15_六个方向十八项相关工作的机制与例子详解.md` | 用工作实例展开六个方向 |
| `16_端侧智能体近期八个概念方向与三十五篇arXiv论文调研.md` | 面向端侧智能体的进一步检索入口 |

这些文件记录的是当时调研；本节没有重新核查所有论文的最新录用、开源与下载状态。用户希望以本地原文和外部证据支撑判断，不能只凭概念相近就宣称创新或已复现。泛化讨论同样需要区分“新设备能力可以通过 inspect/描述暴露”和“模型确实能正确迁移”，后者需要未见设备、家庭及参数的测试。

### 8.2 HomeGenii：原生HA链路已经跑通

用户持续追问的核心是 **HA 官方提供什么接口、模型要填写什么、谁决定脚本服务名**，可视化和 HTTP 传输细节优先级很低。普通自动化直接填写 `triggers / conditions / actions`；触发器决定何时启动，条件决定启动后是否继续，动作决定做什么。conditions 可省略，但不能一般性地与 triggers 合并：例如“PM10 超阈值时，若有人在家才开净化器”，触发事件与执行门控职责不同。

HomeGenii的产物是自动化配置与Python脚本：官方automation触发后调用官方`python_script`，脚本再通过设备服务控制MQTT接入的SimuHome，并分别回读HA与SimuHome核验。最初只有自写解释器的demo已补齐为原生部署；已验证夜间复合任务的事件触发、时钟触发和阈值边界，结束时恢复设备并禁用演示自动化。**这只证明一个复合任务的原生链路跑通，不能说50题已部署到HA，也不能把执行符合脚本预期当成脚本符合用户需求。**

### 8.3 HomeGenii：本地轻量替代的范围

`homegenii_lite_demo`实现参考检索、裁剪压缩、模型生成、格式检查与执行验证。检索以TF-IDF、脚本行为特征和轻量分类替代论文组件；压缩主要是字段裁剪、去注释与格式规范，未完整复现论文的神经检索和压缩方法。先有25条人工参考规则，后另建共享50条参考库，二者不是同一批数据。

原论文以HA为执行后端，检索和生成依赖私有云／商业模型，没有手机或Jetson小模型实测。本地demo和论文任务、数据、判据不同，成绩不能直接横比。论文与方法对应见[deploy/08](../../deploy/08_HomeGenii轻量复现_方法对应与实测结果.md)。

### 8.4 50题构建与判分的基本关系

程序预先定义需求与独立预期，DeepSeek辅助生成问题和参考规则，冻结后再让模型答题。原50题覆盖10类任务、271个场景；候选规则在自写虚拟时间运行时中执行，**将HA风格接口的模拟执行结果，与题目预先规定的“某时某刻设备状态、必要动作及发生时机”比较。** 这里没有连接真实HA或SimuHome，评分也不以候选脚本自身的预期为标准。

检索、压缩及调用顺序由外围Python程序固定编排，不是模型自主选择工具。格式、语法、实体及允许接口不合格时，最多生成三次；执行评测失败不会反馈隐藏答案重答。程序能执行与符合用户需求是两层检查，测试场景覆盖也可能不足。

### 8.5 DeepSeek旧50题：94%是原判据下的历史成绩

原冻结场景下DeepSeek为47/50。后续发现Q021虽原来通过，却在“开门通知→关门→再次开门”时未清除记忆标记，漏掉第二次应有通知。原题、回答及94%历史成绩保留，同时注明这是一处已知漏测；不能据此宣称规则全面正确。原始证据与复核见[deploy/10](../../deploy/10_50题构建与DeepSeek生成评测.md)。

### 8.6 本地0.6B旧50题：关闭思考的首轮基线

Qwen3-0.6B Q4_0在RTX 5060 Laptop上五路并发，关闭思考，原50题最终5/50；使用与DeepSeek相同的首轮提示。主要问题是照搬参考实体／阈值、接口与行为错误。它是特定提示、量化及运行条件下的结果，不代表0.6B能力上限；后续开思考和更大模型已完成，见第9节。配置、逐题失败与耗时留在[deploy/11](../../deploy/11_本地Qwen06B关闭思考五路并发50题评测.md)。

### 8.7 详细入口与接续边界

HA接口与完整例子见[deploy/07](../../deploy/07_HA自动化规则接口与SimuHome执行链路说明.md)、[deploy/09](../../deploy/09_HomeGenii核心接口与Agent组件说明.md)；运行入口见[HomeGenii运行说明](../../homegenii_lite_demo/01_运行说明.md)和[50题实验说明](../../homegenii_lite_demo/02_50题实验运行说明.md)。本节只保留复现概况，服务参数、脚本名、请求与轨迹按需回到这些专题文档查。

冻结数据与旧评分不为提高成绩直接改写，后续修订另立版本。DeepSeek凭据与HA令牌留在被忽略的本机配置中，不写入context或Git；服务是否在线应实时检查，旧验收状态不能当作当前状态。

## 9 2026-11-29～12-07补记：多篇轻量复现、MiCU规格token验证与后续方向

本节记录截至12月7日的实验进展，12月8日按用户要求精简交接内容；本次没有重跑实验。第0～7节为较早快照，研究主线与研究诉求保留；后续实验状态以本节和链接中的专题文档为准。

### 9.1 多篇复现：做了什么，结果如何

这些demo验证论文核心流程或指定机制，每个组件允许简化；不能当作严格复现原论文成绩。

| 工作与详细入口 | 本地实现与主要结果 |
|---|---|
| [AdaHome核心](../1129%20adahome复现/1_AdaHome_核心思想与轻量复现.md)、[完整复现](../1129%20adahome复现/2_AdaHome_从数据构建到执行评测的完整复现.md) | Qwen1.7B按意图分类，选择直接动作／短草稿，并利用偏好记忆。90题中直接JSON63题、始终短草稿42题、分类分流59题通过，未重现分流优势。 |
| [MiCU规格token压缩](../1129%20adahome复现/3_MiCU复现文档.md) | 以Qwen0.6B学习8种规格的特殊token。训练后完整规格与压缩输入均128/128，输入token约减少56%；只验证压缩机制。 |
| [SAGE简版](../1129%20adahome复现/4_SAGE接入DeepSeek简化验证.md) | 复用原项目Agent与工具流程，适配DeepSeek、本地存储及CLIP，实际尝试14题；独立图片探针6/6。流程可运行，不代表全部任务通过。 |
| [CIDER简版](../1129%20adahome复现/5_CIDER_本地Qwen4B简版复现.md) | 离线建知识，在线用Qwen4B检索、规划并执行。25题中完整流程16题、单步RAG16题、无图谱15题通过，尚未重现性能优势。 |
| [Harmony简版](../1129%20adahome复现/6_Harmony_本地Qwen17B简版复现.md) | Qwen1.7B分担Handler、Agent、Controller。三组各24轮：直接提示15轮、Harmony17轮、屏蔽记忆15轮通过。 |
| [MCP版HARMONY梳理](../1129%20adahome复现/7_HARMONY_MCP_论文说明.md) | 仅梳理架构与例子，尚未复现；与上一行5页Harmony是不同作者的独立工作。 |

1129根目录现保留复现和分析文档，原文、辅助材料、配图及历史版本各进子目录；[材料索引](../1129%20adahome复现/辅助材料/6_Harmony_材料索引.md)供按需查阅。1130中的MiCU过程记录属于同一轮实验，最新总说明以1129第3份为准。

### 9.2 HomeGenii后续评测：更大模型与思考开关

已新增较简单的共享50条参考规则与100题，并完成DeepSeek、0.6B、1.7B、4B评测。新100题最多三次生成后的整题通过数如下；纠错只针对格式和接口等检查，执行评分不通过不重答。

| 模型 | 关思考 | 开思考 |
|---|---:|---:|
| Qwen3-0.6B | 14/100 | 40/100 |
| Qwen3-1.7B Q8_0 | 97/100 | 87/100 |
| Qwen3-4B Q4_K_M | 100/100 | 97/100 |

新题DeepSeek为100/100。旧题也已完成复测，但提示及判据与新题有差异，不能合并成严格因果结论。4B新题开思考的三道下降题均增加了未复位的memory门控，挡住第二次合法事件；1.7B还存在语法、接口与额外条件等错误。memory是本地模拟运行时提供的对象，不是HA官方自动提供的能力；不能把思考增加等同于正确率必然提高。

详见[旧50题开思考](../../deploy/12_原50题Qwen开启思考复测.md)、[新100题](../../deploy/13_新50条参考与100题三组评测.md)、[1.7B与4B对照及轨迹分析](../../deploy/14_1.7B与4B新旧题开关思考八组评测.md)。

### 9.3 AdaHome：流程与结果的解释边界

外围程序编排同一Qwen的不同提示：提取意图后检索偏好；命中则由程序加权预测动作，不再调用模型规划，未命中才分类并选择规划提示。用户确认或纠正后的动作写回记忆。这是编排好的工作流，不是小模型自主选择三种工具；短草稿由提示要求，未使用Qwen原生thinking开关。

偏好实验三组各72轮，无记忆／最近一次匹配／时间加权在反馈前分别答对4／46／45轮；反馈后均执行正确，不能把纠正后的结果当成模型原提议全对。原论文有自己的题目，本地另行合成数据并增加对照；当前结果说明复杂流程在小模型上未必更好，不能据此推断作者有意挑选数据。完整提示与电影夜例子见[2.1文档](../1129%20adahome复现/2.1_AdaHome_三次调用的完整提示词与输出.md)。

### 9.4 MiCU：只验证规格token压缩，不扩张为整篇复现

原文先学习“规格↔token双向映射”和细粒度规格问答，再进入后续训练；本地保留这两步，追加简化任务SFT，采用LoRA和新增token向量，没有复现整套课程学习、CoT强化学习及推理优化。压缩对象是静态能力规格，设备ID、房间、名称与当前状态仍正常输入。

原模型完整规格48/128、未训练token 2/128；训练后两种输入均128/128。移除规格降至94/128，交换token后也能按新规格正确作答，支持模型确实使用了所学规格；这两组是本demo补充检验。范围限于8种已知规格、4种明确意图，未验证未知规格或真实HA，也没有独立证明各训练阶段的贡献。

本机没有证明稳定的速度收益；文档中的骁龙8E5时延是旧吞吐数据换算，属于估算，不是手机运行MiCU的实测。数据规模、完整分组、训练资源与计时细节统一查[第3文档](../1129%20adahome复现/3_MiCU复现文档.md)。

### 9.5 最新检索方向：排除硬件、算子及token压缩／解码策略

用户当前更关注算法、模型和智能体软件层面的推理加速；明确不关注算子和硬件优化，也暂排除token压缩、投机／多token解码。12月7日联网查到以下候选；目前核对的是arXiv元信息和摘要，未下载这轮全部论文、未全面审读正文、未开始新复现。

| 候选工作 | 机制与当前判断 |
|---|---|
| [Small LLMs: Pruning vs. Training from Scratch](https://arxiv.org/abs/2606.14150) | 2026-06，比较深度、宽度等裁剪及恢复训练；不等于证明手机上的实际加速。 |
| [MNN-Pocket-0.3B](https://arxiv.org/abs/2611.12311) | 2026-11，关注其多教师on-policy蒸馏等模型训练部分，不把整体设备吞吐归功于单一训练步骤。 |
| [One Size Does Not Fit All](https://arxiv.org/abs/2609.14144) | 2026-09，按部署任务分布校准中间层早退；文中也发现token级相似不保证最终答案正确。 |
| [Intent-Aware Caching](https://arxiv.org/abs/2611.09715) | 2026-11，意图感知KV缓存淘汰与复用，减少重复prefill；通用服务实验不能直接当手机收益。 |
| [SKILL-DISCO](https://arxiv.org/abs/2606.26669) | 2026-06，从轨迹提炼可执行的参数化控制流，减少逐步LLM调用；ALFWorld、WebArena实验。 |
| [Progress-Aware Distillation（ProD）](https://arxiv.org/abs/2610.19439) | 2026-10，惩罚小模型智能体停滞和重复失败，覆盖0.6B～8B；与现有小模型执行实验较贴近。 |

当前倾向优先读ProD和SKILL-DISCO，属于适配判断，未设置新训练目标。新研究应保留直接生成的强基线，比较任务成功率、模型调用／重试与端到端耗时；不要仅因模块更复杂就声称更有效。

### 9.6 后续context怎样写

**研究初心、研究主线和用户对选题的判断要完整保留；复现别人的工作只记录怎么复现、大致结果、主要限制及详细入口。** 具体提示词、逐题轨迹、训练材料编号、服务参数和图表修改过程留在专题文档，不在context逐步复述。解释同一事物时保持名称一致，专题文档沿用“先整体架构、再围绕实例”的讲法。

原始回答、冻结数据、评分与检查点不得为改善成绩直接改写。旧归档已提交推送，后续文档调整是否提交须查Git；本次没有检查服务在线状态。模型权重、缓存与密钥不进入仓库，图表及代码对应说明继续遵守项目规则。
