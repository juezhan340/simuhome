# context5：HA 多插件建模、SmartThings/MCP 与规则基准

最后修改：2026-12-07 20:31（Asia/Shanghai）

本文件接续 `context1.md`～`context4.md`，记录 2026-11-21 至 11-24 新形成、且此前 context 尚未覆盖的内容。`context4` 的主线是 DSH 与端侧 Agent Harness；本文件回到智能家居论文主线，整理 Home Assistant（下文简称 HA）多插件语义、SmartThings 虚拟设备、两套 MCP 的真实接口、冰箱跨插件建模、SMH-Bench 与 HomeGenii 的规则任务，以及当前论文三创新点和范围边界。详细证据分别保存在 `finally new paper\1024` 与 `finally new paper\1124`。

**接续提示：最新进度见第9节（2026-11-29～12-07），包括多模型思考评测、AdaHome／MiCU等轻量复现、MiCU六组结果和当前论文检索边界。第0～8节保留历史快照；“尚未执行”等状态以对应日期为准。**

```text
工作目录      D:\D_coderesource\simuhome
记录跨度      2026-11-21 ~ 2026-12-07（最新补记见第9节）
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

### 8.2 HA 官方接口：已经澄清并真正部署的部分

用户持续追问的核心是 **HA 官方提供什么接口、模型要填写什么、谁决定脚本服务名**，可视化和 HTTP 传输细节优先级很低。普通自动化直接填写 `triggers / conditions / actions`；触发器决定何时启动，条件决定启动后是否继续，动作决定做什么。conditions 可省略，但不能一般性地与 triggers 合并：例如“PM10 超阈值时，若有人在家才开净化器”，触发事件与执行门控职责不同。

HomeGenii 的关键扩展可以这样理解：**产物 1 是 automation 配置，产物 2 是 Python 脚本；产物 1 的 actions 驱动产物 2。** 脚本丰富动作中的循环、聚合、状态记忆或条件处理，两份产物分别部署。普通规则也使用官方 automation，只是 actions 可以直接调用设备服务。

```text
模型生成 automation 配置：triggers / conditions / actions
                    │ actions 指定 python_script.<文件名>
                    ▼
官方 automation 触发 → 官方 python_script 执行 Python 文件
                    → HA 设备服务 → MQTT → SimuHome 设备状态
                    → 同时回读 HA 状态与 SimuHome 属性核验

Python 源文件写入 /config/python_scripts/<文件名>.py
                    → python_script.reload 发现文件并注册同名服务
```

自动化配置使用官方 `/api/config/automation/config/{id}` 管理。Python 脚本通过本机绑定的配置目录落盘，然后调用官方 `python_script.reload`；本次没有使用一个通用的“REST 上传 Python 源码”接口。文件名决定 `python_script.xxx` 的后缀，`services.yaml` 可补充说明与字段描述，不承担脚本服务名单的注册职责。官方集成源码在 `ha_core_official/core/homeassistant/components/python_script/__init__.py`，文档为 https://www.home-assistant.io/integrations/python_script/ 。

最早的 demo 只在自写解释器回放，再桥接一次设备动作，未补齐原生脚本部署。用户指出后已重做。HA 原先没有启用 `python_script`，这轮已加入顶层配置、创建目录、通过官方配置检查并重启。配置备份为 `D:\homeassistant\config\configuration.yaml.homegenii_backup_20261127_225341`。**现在已有官方集成与实际脚本，不能沿用早期“只有模拟”的说法；50 题评测则仍然是模拟。**

| 已部署对象 | 值与验收范围 |
|---|---|
| HA / 配置目录 | Docker `homeassistant`，验收时版本 2026.6.4；`D:\homeassistant\config` 映射 `/config` |
| 服务地址 | HA `127.0.0.1:8123`；SimuHome `127.0.0.1:8000`；MQTT `127.0.0.1:1883`，新会话需实时检查存活 |
| Python 文件与服务 | `D:\homeassistant\config\python_scripts\homegenii_native_night.py` → `python_script.homegenii_native_night` |
| 自动化配置 ID | `homegenii_native_night_v1`；实体 `automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi` |
| 触发与动作 | 23:00 或 `homegenii_native_request` 事件；actions 调用脚本，再发 `homegenii_native_completed` |
| 完整需求 | 关电视和主灯、开侧灯；真实 PM10 大于参数阈值时开净化器，否则关净化器 |
| 原生验收 | 实际 PM10=25，阈值默认 75、24、25、26 四轮事件全部通过；另临时设为约 12 秒后的时刻，完成真正的时钟触发后恢复 23:00 |
| 验收后状态 | 四开关恢复 on；演示自动化保留但禁用，Python 脚本和集成保留；此前 PM10>75 开净化器的普通规则保留启用 |

本例真实实体是 `switch.simuhome_living_room_tv`、`switch.simuhome_living_room_main_light`、`switch.simuhome_living_room_side_light`、`switch.simuhome_living_room_purifier` 和 `sensor.simuhome_living_room_pm10`。模拟灯投影到 HA 后属于 switch，不应擅自换成 light。验收订阅完成事件后再触发，并检查脚本响应、HA 状态和 SimuHome 的 OnOff 属性；没有伪造 PM10，也没有用 `automation.trigger` 替代时钟测试。

原生证据在 `homegenii_lite_demo/outputs/native_ha_25rules_20261127`。**这里跑通的是一个完整的复合夜间任务，不能说 25 条参考规则或 50 道题已全部部署到 HA。**

### 8.3 HomeGenii 论文依据与本地轻量替代

论文为 *Retrieval-augmented Generation of Enhanced Trigger-action Programming Rules in Smart Home*，DOI [10.1145/3789673](https://doi.org/10.1145/3789673)。本地全文：`finally new paper/论文/1111_规则相关的论文/06_HomeGenii_IMWUT-2026_中文.txt`，PDF 同名。作者[公开仓库](https://github.com/universeMorn/HomeGenii)只提供部分检索、压缩、聚类脚本及示例，并非完整部署系统；本地来源固定版本 `75aed4091856f066c08f0ea90ec7a89e057a6f06`。

原文参考规则库为 **101 条专家规则**，不是 101 道评测题。包含安全、效率、健康、个性化目标，以及状态机、轮询/超时、事件序列、聚合、条件循环五类模式。本地先有 8 条，按用户要求扩到 **25 条人工参考规则**，五类模式各 5 条，分布为安全 6、效率 7、健康 6、个性化 6；对应 27 个合成实体。25 条参考自身的场景验证通过，不能把它算作模型生成的 25/25 正确率。历史 8 题真实模型生成是 7/8，另一个独立口径。

轻量实现位于 `homegenii_lite_demo`：`fixtures.py` 保存 25 条库，`core.py` 使用字符 TF-IDF 与 AST 行为计数融合、KMeans 聚类、LogisticRegression 查询分类，取前三簇中的两条参考；原 25 条库用 4 簇，后面的 50 条实验库用 5 簇。这里替代了原文更复杂的嵌入/聚类组件，并未复现其全部模型权重。压缩保留 description 与 script 等所需字段，再去注释和冗余格式；原生示例参考记录从 1367 字符变成 464 字符，其中包含字段投影，**只能说脚本 AST 相同，不能说整个原始记录无损，也不能把字符比例当 token 比例**。

原文实验的 Pi 5 承担 HA 和家庭请求/上下文，检索、CodeT5 等位于 EPYC/120GB RAM/RTX4090 私有云，生成使用 GPT-5、Gemini 2.5 Pro、DeepSeek R1 商业模型。没有手机/Jetson 本地小模型推理实验，也没有同一模型 thinking 开关的受控对照；CoT 基线不等于测试了 thinking 档位切换。原文 HomeGenii 在四种家庭配置下，GPT-5 约 78.22%～81.19%、Gemini 约 82.18%～84.75%、R1 约 77.23%～80.20%；还有检索、压缩、消融和 15 人用户研究。后续我们的 94% 与原文约 84% 的任务、数据和判据不同，不能直接作优劣比较。

### 8.4 50 题如何构建、执行和判分

用户要求问题与规则构建、后续求解都真实调用 DeepSeek。已完成的是 **50 道问题＋一个共享的 50 条参考规则库**，并非 50 个互相独立的私有规则库。与前述人工 25 条库分开保存。数据位于 `homegenii_lite_demo/outputs/benchmark50_20261128`。

```text
benchmark_contracts.py 定义受控语义规格、参考/测试参数及独立期望
       ↓ DeepSeek 生成参考规则源码和完整中文问题；参考验证后冻结
50 条共享参考库 + 50 个问题 + 合成家庭 + 271 个原始验收场景
       ↓ 检索两条参考并压缩；宿主程序组装上下文
生成模型输出规则 → 静态检查（最多三轮，仅结构/实体等错误反馈）
       ↓ 通过后执行，行为错误不返回隐藏答案、不再据此修复
自写 Engine/Interpreter/Home 执行候选 → 独立 oracle 生成期望 → grade 比较
```

十个任务族各五题：阈值、定时、分组模式、分支模式、持续时间、冷却、有序事件、双事件、聚合、功率预算；映射到论文五类模式各十题。每个家庭 29 个合成实体，参考与测试使用不同实体命名及参数，每题 4～7 个场景，合计 271 个。构建阶段实际调用 159 次（含纠错），生成 50 条合格参考与 50 个问题后冻结题目、规则、家庭和相关执行/评分代码哈希。

`runtime.py` 是我们自己写的模拟运行时，**没有连接 HA 或 SimuHome**。`Home` 保存内存状态和调用日志，`Engine` 使用虚拟时钟调度状态变化、阈值跨越、定时、持续时间与取消，`Interpreter` 解释受限 AST；其中 `hass.states.get`、`hass.services.call` 都是本地代理。`devices / memory / event / home.weather` 等辅助对象是模拟环境约定，生成的代码不能直接视为官方 `python_script` 可部署代码。

`benchmark_contracts.py` 的 oracle 根据声明式规格与输入事件单独计算期望，不执行候选程序，也不把参考脚本当判分真值。评分对照每一步状态、服务调用时刻、次数及目标；同一时刻独立动作顺序可忽略，通知正文只要求非空。这降低了与候选实现共用代码的偏差，但测试覆盖仍可能不充分。模型输入看不到隐藏规格、场景或期望。

这套流程由宿主程序固定检索和执行，**不是模型自主调用 MCP 的完整 Agent 测试**。50 题也不是 50 种独立新任务族，且由同一模型辅助构建和求解，部分问题直接写了实体 ID/API 词汇，不能据此宣称真实自然语言或未见家庭的泛化能力。`benchmark_extra_checks.py` 后来补了 35 个异构聚合、功率分配、同时事件用例，只复查既有输出，不重新调用模型，不覆盖原始分数。

### 8.5 DeepSeek 结果与必须保留的 Q021 漏测

配置为 `deepseek-flash`、thinking disabled、temperature=0、输出上限 2200、JSON object。50 题求解实际 50 次调用，首轮均通过静态检查，**首次与静态修正后同为 47/50＝94%**。原始失败为 Q011、Q014、Q031：前两题主要控制目标正确，但额外发了需求外通知，严格调用轨迹不通过；Q031 只监听后续 motion、读取从未正确记录的到家时间，漏掉合法事件序列。请求加静态/模拟验收的耗时中位数约 2.58 秒、最长约 3.46 秒，未计入检索压缩及真实设备执行，不能称完整端到端响应。

**在编写 10 文档解释模拟器时，后来发现原来通过的 Q021 有生命周期缺陷。** 题目要求开门持续 45 秒通知、关门取消、再次开门重新计时。原测试覆盖正常与提前关闭，却没有覆盖“已通知→关门→再次开门→第二次通知”。模型用 `memory['notified']` 防重，但重置逻辑放在只对开门触发的脚本 else 分支，关门时根本不会执行。

```text
新增复核：t=10 开门 → t=55 第一次通知 → t=56 关门 → t=57 再开门
期望结果：t=55、t=102 各一次通知
实际结果：只有 t=55 一次；第二轮被未重置的 notified 标记挡住
```

证据是 `outputs/benchmark50_20261128/Q021_lifecycle_audit.json` 及同名中文说明。**保留原冻结数据、答案和 94% 历史成绩不变，并明确标注它只是原 271 场景下的通过率；至少已知 Q021 是原判据的假阳性。** 35 个此前补充用例也没有抓到该缺陷。尚未做全 50 题的生命周期扩展审查；不能说补充检查已证明全面正确，也不能悄悄把原分数换成另一个口径。

### 8.6 本地 Qwen3-0.6B：关闭思考、五路并发已跑完

用户随后要求用本地 0.6B，先关闭思考，五路或十路并发评测同一 50 题。实际选择五路，已完成。权重是 `D:\_cache_staging\qwen3-06b-gguf\Qwen3-0.6B-Q4_0.gguf`，382156480 字节，SHA256 `33bcc57074ec7b6eada5a90651ee546ec0c2b271002c22baf9f1b2dd1e8f75cb`。它是 **Q4_0 量化 GGUF**；不要写成 FP16 基线，文件名本身也没有 Instruct 后缀。

| 项目 | 已验证设置与结果 |
|---|---|
| 后端与硬件 | `D:\D_program\llama.cpp\vulkan-b10991\llama-server.exe`；NVIDIA RTX 5060 Laptop GPU 8GB，Vulkan1 |
| 服务与并发 | 本轮临时服务 `127.0.0.1:18086`，一个模型、五槽、五请求线程；现场 `/slots` 确认五槽同时处理 |
| 关闭思考 | `--reasoning off --reasoning-budget 0`，模板与请求 `enable_thinking=false`；98 次正式输出均无思考内容 |
| 上下文与生成 | 总上下文 40960、每槽 8192，禁止 context shift；temperature=0，max_tokens=2200，JSON object |
| 首轮与修正后 | **均为 5/50＝10%**；26 题静态合格，24 题静态失败，合格中的 21 题行为失败 |
| 实际调用 | 98 次正式调用＋一条 smoke；24 道静态失败各尝试三轮；没有 HTTP 失败或云端兜底 |
| 通过题 | Q006、Q007、Q008、Q009（定时类）和 Q043（最小值聚合） |
| 时间 | 生成与验收合计 181.39 秒，不含加载；单题中位 11.47 秒、最长 115.58 秒，含共享服务排队及可能纠错 |
| 资源与清理 | 运行时显存约 5.8GB，包含五槽 KV 预分配；已停止本轮创建的模型服务，未操作既有 HA/SimuHome 进程 |

逐题核验了本地与 DeepSeek **50 个首轮 system/user 字符串完全相同**，检索器和冻结数据/评分代码未改。两次回答达到 2200 token 上限，保留并计入结果。模型模板、分词器、量化和后端不同，不能把分数差归结为单一模型规模或量化因素，也不能直接比较两种 tokenizer 的 token 成本。

主要错误包括把参考实体原样抄到新家庭（Q003 三轮仍引用不存在的 `ref_*`）、把阈值 75 写成参考中的 60（Q001），以及把设备分组控制误写成对同一盏灯先关后开（Q013）。24 个最终静态失败中，18 个触发器实体不存在、1 个脚本实体不存在、1 个阈值类型问题、4 个输出字段问题。仅提高 JSON 合法性不能解决全部错误。

输出在 `homegenii_lite_demo/outputs/qwen06b_50_nothink_20261128`：`answers` 保存 50 份完整提示、回答和判分，`raw_calls` 保存 98 次正式请求与 smoke 原始响应；`evaluation_summary.json`、`failure_analysis.json`、`live_parallel_slots.json`、`non_thinking_verification.json`、`final_verification.json` 保存统计与验证。适配器 `local_qwen_provider.py` 只访问 localhost，`run_qwen06b_benchmark.py` 复用原评测逻辑，相关中文说明齐全，适配器两个针对性测试通过。

这是**笔记本 GPU、长 RAG 提示、Q4_0、无专门训练/调参、关闭思考**的结果。没有进行 thinking 开启、去 RAG、提示优化、SFT、其他量化或手机/Jetson 对照。10% 不能当成 0.6B 的能力上限；与 94% 一样，它也使用原 271 场景判据，完整生命周期仍有覆盖限制。

### 8.7 新会话直接读取的文件与操作边界

| 入口 | 内容 |
|---|---|
| [deploy/07：HA 自动化接口](../../deploy/07_HA自动化规则接口与SimuHome执行链路说明.md) | 槽位、自由 TAP、官方接口、触发/条件/动作关系和 SMH-Bench 例子 |
| [deploy/08：HomeGenii 轻量复现](../../deploy/08_HomeGenii轻量复现_方法对应与实测结果.md) | 真正原生 HA 全链路、论文模块映射、替代与实测 |
| [deploy/09：接口与 Agent 组件](../../deploy/09_HomeGenii核心接口与Agent组件说明.md) | 双产物图、编号 0～7 流程、紧跟图的完整例子、末尾 25 条参考表 |
| [deploy/10：50 题与模拟器](../../deploy/10_50题构建与DeepSeek生成评测.md) | 构建、执行/评分图、Q021 漏测和 DeepSeek 成绩限制 |
| [deploy/11：本地 Qwen 结果](../../deploy/11_本地Qwen06B关闭思考五路并发50题评测.md) | 五路并发配置、10% 结果、错误和耗时证据 |
| [代码运行说明](../../homegenii_lite_demo/01_运行说明.md) | 原生、模拟、50 题和本地模型入口 |
| [50 题实验运行说明](../../homegenii_lite_demo/02_50题实验运行说明.md) | 构建、冻结、恢复执行和判分口径 |

`09` 的第二张图与例子按 0～7 一一对应，25 条长表已按用户要求移到文末，后续不要破坏这个顺序。图若修改，必须改成带版本的新 SVG 文件名，同步 Markdown 引用，生成同名 `_preview.png` 并查看。文档开头更新实际保存时间。代码/JSON 的中文同名说明也需同步，函数和模块保留中文注释。

DeepSeek 凭据已保存到 `homegenii_lite_demo/.env`（忽略跟踪）；模型客户端优先读该配置，也支持显式配置文件。**不要把密钥内容复制进接续文档、输出或 Git。** HA token 位于 `_secrets/ha_token.txt`。可选旧页面 `localhost:8767` 属于早期模拟审阅/回放，不能当原生部署入口；旧 app 重启曾被自动审批拒绝，运行进程可能仍用旧配置，CLI 的新配置验证则已成功。不要用旧页面状态推断当前原生链路是否完成。

接下来有价值的工作是扩展生命周期/重复事件/取消重启的判据覆盖，并在明确冻结版本下重新比较；或者根据用户指令再做 thinking、短提示/去 RAG、实体绑定或训练对照。**这些都尚未执行，也没有获得一个新的自动训练或长期实验目标。** 当前交接先保留原始证据，不改冻结的 `runtime.py / core.py / benchmark_contracts.py` 和原数据来“修高”成绩；若需要改，另立清晰版本并保留旧结果。

这次只修改本接续文档，没有新建 context 文件。服务运行状态、进程号与版本以后均应实时检查；本节所述原生设备恢复和模型服务清理是验收结束时的状态。

## 9 2026-11-29～12-07补记：多篇轻量复现、MiCU规格token验证与后续方向

本节是当前接续入口。第0～8节保留历史记录；其中“思考复测尚未执行”“本地只有0.6B评测”等表述对应当时快照，不能覆盖本节列出的新材料。本轮主要更新解释、配图、结果图与交接，没有重新训练或重跑批量实验。

### 9.1 先读哪些文档，哪些工作已经实际运行

| 入口 | 当前内容与状态 |
|---|---|
| [HomeGenii 12：旧题开启思考](../../deploy/12_原50题Qwen开启思考复测.md)、[13：新100题](../../deploy/13_新50条参考与100题三组评测.md)、[14：1.7B与4B八组](../../deploy/14_1.7B与4B新旧题开关思考八组评测.md) | 旧50题、新100题及0.6B／1.7B／4B开关思考结果；14已结合逐题轨迹解释下降原因。旧、新条件有差异，不能合并成严格因果结论。 |
| [1 AdaHome核心](../1129%20adahome复现/1_AdaHome_核心思想与轻量复现.md)、[2 完整复现](../1129%20adahome复现/2_AdaHome_从数据构建到执行评测的完整复现.md)、[2.1 完整提示与输出](../1129%20adahome复现/2.1_AdaHome_三次调用的完整提示词与输出.md) | 以电影夜例子解释宿主编排、偏好命中／未命中、三次独立模型调用和实际确认执行；数据与评分保留。 |
| [3 MiCU规格token复现](../1129%20adahome复现/3_MiCU复现文档.md) | 已完成0.6B训练与128题六组评测；本轮重写数据说明、例题记录、训练／答题／评测图及三张结果数据图。 |
| [4 SAGE接入DeepSeek](../1129%20adahome复现/4_SAGE接入DeepSeek简化验证.md) | 复用原项目Agent工具流程，适配DeepSeek与本地存储，实际尝试14题，CLIP独立图片探针6/6；不能把未调用图片工具的失败归因于CLIP。 |
| [5 CIDER本地4B](../1129%20adahome复现/5_CIDER_本地Qwen4B简版复现.md) | 第二轮25题，完整CIDER16/25、单步RAG16/25、无知识图谱15/25。组件跑通，性能优势尚未复现。 |
| [6 Harmony本地1.7B](../1129%20adahome复现/6_Harmony_本地Qwen17B简版复现.md) | run_v4三组各24轮：直接提示15/24，Harmony三模块17/24，屏蔽记忆读取15/24。保留模型原始错误与外围修正边界。 |
| [7 MCP版HARMONY](../1129%20adahome复现/7_HARMONY_MCP_论文说明.md) | 仅梳理论文架构与例子，没有运行这篇19页论文的复现；它与第6份5页Harmony是不同作者的独立工作。 |

1129目录保留以上现行说明。1130目录仍有MiCU早期两份过程记录，最新总复现文档以1129内第3份为准；不要再把第6份Harmony与第7份MCP版HARMONY混为一篇。

### 9.2 HomeGenii较新结果与此前快照的关系

现有第14文档记录如下，本轮未重新跑批：

| 新100题，最多三次生成后的整题通过 | 关思考 | 开思考 |
|---|---:|---:|
| Qwen3-0.6B | 14/100 | 40/100 |
| Qwen3-1.7B Q8_0 | 97/100 | 87/100 |
| Qwen3-4B Q4_K_M | 100/100 | 97/100 |

新题DeepSeek组100/100。旧50题记录仍保留：0.6B关5／开11；1.7B关30／开26；4B关29／开36；DeepSeek原判据47/50。旧判据覆盖和提示版本不同，尤其第8节已记录Q021漏测，不能仅按总分声称开启思考普遍更强。

新100题里，4B三道下降题均有额外memory门控，第一周期写标记后不复位，挡住第二次合法事件。1.7B还有格式、Python语法、接口、不合法数值比较以及额外动作条件等错误。M07只检查格式、语法、实体与允许接口，不确认需求语义；格式反馈最多三次生成，执行评分失败不会给标准答案重答。memory属于本次自写运行时接口，不能称为HA官方自动提供的能力。

### 9.3 AdaHome：完整工作流已澄清，分流优势未在本次1.7B上重现

相同Qwen权重由外围Python程序按不同提示分别调用；提取、分类、规划每次均为新的system＋user请求，没有自主选择工具的统一会话。分类结果决定采用哪份规划提示，不能说模型自动调用了三种工具。命中偏好历史后，由程序按相似度和时间加权预测设备状态，跳过分类及规划；这一步不再调用Qwen。

```text
提取核心意图 → 检索偏好历史
  ├─ 命中：程序加权预测设备状态 → 检查、确认、执行、保存反馈
  └─ 未命中：模型分类 → 外围程序选择提示 → 模型生成动作
             → 检查、确认、执行、保存反馈
```

三种单轮策略各答同样90题：始终直接JSON63/90，始终短草稿42/90，先分类再分流59/90；语义审查是另一个60题口径，不能混成规格通过率。短草稿组有较多格式失败；当前结果支持“复杂流程未必提升小模型最终成功率”，不能推断作者有意挑选数据。原论文附录F已给完整90题；本次用了另行合成的90题和自行增加的三策略对照，后续严格对照应明确数据来源差异。

偏好交互三组各72轮，反馈前提议正确分别为无记忆4、最近一次匹配46、时间加权45；反馈后执行都72/72，不能把用户纠正后的结果当模型原提议全对。电影例子首次提取movie night、检索未命中、分类AMBIGUOUS、模型只开灯；模拟用户纠正为电视on／灯off后执行并保存。第二次命中后只调用提取模型，用户选择拒绝，未执行、未新增反馈。

历史三次请求墙钟合计0.6297秒；后续关闭提示缓存的五轮复测三次调用合计中位约0.6313秒。它们都不包含人工等待、加载与整套设备执行。2.1已逐字保存原始system、user、输出与生成参数；movie night映射是本次提示中的约定，不能据此宣称原文具备完全可靠的任意意图归一化。

### 9.4 MiCU：本轮最完整的机制验证及解释口径

本次只复现论文§2.4的设备规格特殊token机制。原文明确先做“规格↔token双向映射”，再做动作、范围等细粒度规格问答，并将其放在后续课程学习、CoT监督微调及强化学习之前。本地保留这两个适应步骤，再做简化任务SFT；没有复现完整课程学习、CoT强化学习、FP8或推测解码。论文链接为https://arxiv.org/abs/2606.01099。

| 固定材料编号 | 数据与用途 |
|---|---|
| ① 静态规格 | 4类设备各两种范围，共8种；规格不包含设备ID、房间或当前状态。 |
| ② 双向映射训练对 | 192条，训练3轮；学习特殊token与完整规格互相对应。 |
| ③ 细粒度规格问答 | 512条，训练3轮；学习动作名、类型、范围与power能力。 |
| ④ 训练问题 | 924题×完整／压缩两种输入＝1848条样本，训练2轮。 |
| ⑤ 验证问题 | 64题，不更新模型参数；完整／压缩两种输入均64/64。 |
| ⑥ 正式测试问题 | 128题，每组逐题生成一次，不反馈标准答案重答。 |

流程编号改成S01—S10，避免和材料①—⑥混号。第二章用“原模型／训练后模型×完整规格／规格token”四种条件，各答同一批128题；S05—S07只是一次作答的读题、组装输入、生成回答。第三章S08—S09核对前四组，S10再加移除规格、交换token两组，六组合计768次作答。

| 六组条件 | 严格通过 |
|---|---:|
| 原模型／完整规格 | 48/128 |
| 原模型／未训练token | 2/128 |
| 训练后／完整规格 | 128/128 |
| 训练后／压缩token | 128/128 |
| 训练后／移除规格 | 94/128 |
| 训练后／交换规格token | 按交换后独立预期128/128 |

训练是本地Qwen3-0.6B、LoRA r16＋新增token向量；三阶段循环及保存约26.8分钟，CUDA峰值分配3204.6MiB。它证明8种已知规格、4种明确意图下的机制可行性，没有验证未知规格或真实HA执行；也没有独立消融三阶段的各自贡献。

主线测试题test_light_max_00_1中，书房dev_624登记light_0，对应<spec_token_1>、亮度整数1～100；客厅dev_905登记light_1，对应<spec_token_7>、整数1～10。设备ID不是压缩产物；内部spec_id用于程序查表，模型请求只在spec里放完整description或特殊token，身份、房间、名称和当前状态保持。期望、intent、target_room等出题字段不发给测试模型。训练图另用④中的餐厅dev_639例题，不能把正式测试题当训练样本。

移除、交换是本demo补充的机制检验，原论文未报告同样分组。3.3已加两道实际题：test_light_mid_00_0遮住规格后从正确中间值50答成5，原预期仍是50；test_light_max_00_1互换两灯token后，客厅上限由10变100，模型也输出100，评分必须按新规格重算。交换组72题应变化、56题应不变，全部符合新预期；与旧答案匹配56/128不是交换后的正确率。

正文第4章已加入六组通过率、移除／交换组成、输入长度与计时三张SVG数据图，并保留原表。平均输入398.34→175.09 token，减少56.05%；输出均18.5 token。本机prefill中位207.49→208.36ms，完整生成3625.45→3538.54ms，未证明稳定的速度收益。

4.4另列8E5旧0.6B Q4吞吐线性估算：GPU约0.47→0.33秒，省0.14秒；NPU约0.34→0.28秒，省0.06秒；CPU约3.29→1.59秒，省1.70秒。仅为旧pp256／tg64吞吐换算，未在手机运行MiCU模型，不能当手机实测；[仓库内吞吐摘录](../../micu_token_demo/outputs/8E5_20261016_吞吐记录摘录.md)保存来源及源文档哈希。输出相同，这一项主要减少prefill，多轮是否累积节省还取决于前缀缓存。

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

### 9.6 文档与仓库接续约定

本地资料入口是1129内第1～7份文档；最新MiCU解释以第3份为准。文档应先讲整体架构，再围绕一条实际例题，把记录、程序职责、模型输入输出与独立预期讲清。用户多次要求同一事物统一名称；本轮MiCU用“外围Python程序”替代不明确的“宿主”，材料编号与流程编号分开。

MiCU最近的详细图按用户明确要求改为1600px宽、较小字号，保留全部记录和两份完整规格说明；不要再自动改回大字窄长图。SVG一律新版本名、同步引用与同名PNG，并检查预览。原始回答、正式数据、评分和检查点不得为改善分数直接改写；代码和JSON对应中文说明继续保留。

本次仓库归档收录轻量复现代码、冻结数据、逐题证据和文档配图；模型权重、训练检查点、下载缓存、PDF及密钥继续留本机。SAGE只收录deepseek_demo独立适配目录，官方SAGE-main保持外部来源。服务是否在线本轮没有复查，不应从旧记录推断当前进程存活。

交接归档已提交并推送（bd819c9a）。随后已完成用户追加的SAGE重画任务：第4文档保留第一张源码总架构图，后四张改为本机依赖适配、四张原照片定位餐厅灯、登记条件后开门触发执行、独立验收。图文①—⑥沿用原模块编号，A/B/C仅表示单图阅读顺序；移除旧的强制输入／输出模板。四图采用新版本SVG并生成PNG，实际查看预览；完整设备ID、两次顶层请求和四个状态时点均与run_v1封存轨迹对齐。原题最终判据仍为餐厅灯开关on或亮度大于0，中间过程观察不冒充逐项评分。没有重跑模型或改动正式结果。
