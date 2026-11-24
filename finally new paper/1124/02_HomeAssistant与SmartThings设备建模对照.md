# 02：Home Assistant 与 SmartThings 的设备建模对照

最后修改：2026-11-24 21:13（Asia/Shanghai）

这份文档只回答两个问题：Home Assistant（下文简称 HA）怎样把不同插件接入的设备组织成统一运行接口，SmartThings 又怎样用 Device、Component 和 Capability 描述设备能力。图中的 HA 部分来自本地 HA Core 与 SmartThings 集成源码，SmartThings 部分来自本地 `smartthings-core-sdk`、`smartthings-cli`、Edge Drivers 以及当前虚拟设备的 API 返回。

![Home Assistant 与 SmartThings 的设备建模对照](02_图1_HA与SmartThings建模对照_v6_20261124_1640.svg)

## 1 HA 怎样建模

从部署范围看，一个 HA Core 实例通常对应一个家庭或一个统一管理的站点。这里说的“全局”是“这个 HA 家庭实例内部全局”，并不跨家庭汇总。HA Core 初始化时只创建一个 `StateMachine` 和一个 `ServiceRegistry`，因此同一实例里的插件、设备和 Entity 会共用这两张表。

HA 的树可以分成三个并列部分：设备与功能面、运行状态、全局动作。设备分支从 Config Entry 落到多台 Device，再从每台 Device 落到多条 Entity；State Machine 和 Service Registry 是本 HA Core 实例内的全局表，通过 `entity_id` 和 `domain` 与 Entity 建立关联。

```text
Home Assistant Core 实例：My Home（一个家庭部署）
├─ 设备与功能面
│  └─ Config Entry [1..N]                  一次插件接入实例
│     └─ Device [1..N]                     该接入发现的设备
│        ├─ Device Registry Record [每台 1 条]
│        │  ├─ device_id
│        │  ├─ manufacturer / model / identifiers
│        │  └─ area_id
│        │
│        └─ Entity [每台 0..N 条]
│           ├─ Entity Registry Record [每条 1 条]
│           │  ├─ entity_id
│           │  ├─ device_id → 所属 Device
│           │  ├─ domain = number
│           │  └─ platform = smartthings
│           └─ domain 是 Entity 进入全局动作表的入口
│
├─ 全局运行状态
│  └─ State Machine [本 HA 实例中 1 个]
│     └─ states = { entity_id → State } [每个活动 Entity 1 条独立记录]
│        ├─ number.fridge_cooler_target_temperature
│        │  ├─ state = 5°C
│        │  └─ attributes = {min: 1, max: 7, step: 1, unit: "°C"}
│        ├─ sensor.fridge_cooler_temperature
│        │  └─ state = 6.2°C
│        └─ binary_sensor.fridge_cooler_door
│           └─ state = off
│
└─ 全局动作表
   └─ Service Registry [本 HA 实例中 1 个]
      ├─ number
      │  └─ set_value → NumberEntity 的通用处理函数
      ├─ switch
      │  ├─ turn_on  → SwitchEntity 的通用处理函数
      │  └─ turn_off → SwitchEntity 的通用处理函数
      └─ climate
         └─ set_temperature → ClimateEntity 的通用处理函数
```

三个部分通过下面几条关系连接，图中使用“关联”表达 ID 引用，不能把它们看成父子包含：

```text
Config Entry 1 ──包含接入范围──► Device 1..N
Device 1      ──拥有功能面────► Entity 0..N

Entity Registry.entity_id ──同一键──► State Machine.states[entity_id]
Entity Registry.domain    ──命名空间──► Service Registry[domain].service

number.set_value
├─ Service Registry 找到全局处理函数
├─ target.entity_id 选择一个或多个 Entity
└─ 处理函数再把命令发送到对应 Device
```

`State Machine` 和 `Service Registry` 都与设备分支并列挂在同一个 HA Core 实例下。State Machine 是一张按 `entity_id` 建立索引的当前状态表，不会把多个 Entity 合并成一份设备状态。Device 没有自己单独的 State；一台冰箱有 5 个活动 Entity，State Machine 中就有 5 条独立记录。Service Registry 同样不按设备复制，`number.set_value` 是这个 HA 实例内所有 `number` Entity 共用的动作定义。

这里所谓“合并”，本质上是统一索引和统一访问入口，不是把不同设备的数据融合成一个综合值。插件先把不同厂商的原始语义转换成 HA Entity，HA Core 再把这些 Entity 的当前快照集中放进 State Machine，把可执行动作按 domain 和服务名称集中放进 Service Registry：

```text
设备来源                          HA 统一运行面

SmartThings 冰箱
├─ cooler target temperature ──► number.fridge_cooler_target_temperature
├─ cooler temperature ────────► sensor.fridge_cooler_temperature
└─ cooler door ───────────────► binary_sensor.fridge_cooler_door

小米空调
├─ target temperature ────────► climate.bedroom_ac
└─ room temperature ──────────► sensor.bedroom_temperature

                        集中到本 HA 实例的 State Machine
                        ├─ number.fridge_cooler_target_temperature → State
                        ├─ sensor.fridge_cooler_temperature        → State
                        ├─ binary_sensor.fridge_cooler_door        → State
                        ├─ climate.bedroom_ac                     → State
                        └─ sensor.bedroom_temperature              → State

                        集中到本 HA 实例的 Service Registry
                        ├─ number.set_value
                        ├─ switch.turn_on
                        ├─ climate.set_temperature
                        └─ 其他 domain 的全局动作定义
```

查询时能够一次遍历整个家庭的 Entity 状态，调用时能够使用统一 Service 并按 `target.entity_id` 选择具体设备。来源设备、Component 或厂商接口的差异仍然保留在 Entity 的 `platform`、`unique_id`、attributes 和插件运行数据中，没有被压成同一台“综合设备”。

层级与基数可以压缩成下面这张表：

| 层级 | 一个对象对应多少下层对象 | 具体含义 |
|---|---:|---|
| Config Entry | `1 → 0..N Device` | 一次插件接入可以发现或管理多台设备 |
| Device | `1 → 0..N Entity` | 一台冰箱可以暴露冷藏温度、冷冻温度、门状态等多个功能面 |
| Entity | `1 → 0..1 当前 State` | Entity 加载并可用时，State Machine 中有一条当前快照；禁用或未加载时可能没有 |
| Entity 的 domain | `1 → 0..N Service 名称` | `number` domain 可以提供 `number.set_value` 等动作 |
| 一次 Service 调用 | `1 → 0..N target Entity` | 一次调用可以只控制冰箱冷藏室，也可以同时控制多台冰箱 |

`State Machine` 按 `entity_id` 建索引，因此一台设备有很多 Entity 时，就会出现很多条 State。`Service Registry` 按 `domain + service` 建索引，是一张全局动作表，不按设备或 Entity 各存一份。`number.set_value` 这个 Service 定义可以被所有 `number` Entity 共用；具体控制哪一台设备，由调用中的 `target.entity_id` 决定。

冰箱冷藏室目标温度可以完整落成下面这棵树：

```text
Config Entry: SmartThings 账号
└─ Device: 冰箱 01
   ├─ Device Registry Record
   │  └─ device_id = fridge_01
   │
   ├─ Entity: number.fridge_cooler_target_temperature
   │  ├─ Entity Registry Record
   │  │  ├─ device_id = fridge_01
   │  │  └─ domain = number
   │  ├─ State Machine Record
   │  │  ├─ state = 5°C
   │  │  └─ attributes = {min: 1, max: 7, step: 1, unit: "°C"}
   │  └─ 可调用动作
   │     └─ number.set_value(target=本 Entity, value=4)
   │
   └─ Entity: sensor.fridge_cooler_temperature
      ├─ Entity Registry Record
      │  ├─ device_id = fridge_01
      │  └─ domain = sensor
      └─ State Machine Record
         └─ state = 6.2°C
```

`number.set_value` 的处理函数只有一份，调用时通过目标选中具体 Entity。一个 Service 能同时选择多个 Entity，一个 Entity 也可以被其 domain 下的多个 Service 操作，因此 Service 与 Entity 没有固定的 1:1 对应。

`state` 与 `attributes` 都是当前可读快照。`state` 放 Entity 的主语义值，`attributes` 放范围、单位、枚举选项和附加业务值。能否修改由 domain 对应的 Service 和插件处理函数决定。

### 1.1 房间如何绑定到设备与 Entity

State Machine 和 Service Registry 都不保存房间字段。房间关系由 Area Registry、Device Registry 和 Entity Registry 共同维护，查询或控制时再通过 ID 关联到具体的 Entity 和 State。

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

State Machine
└─ entity_id → State
   └─ 不保存 area_id

Service Registry
└─ domain + service → handler
   └─ 不保存 area_id
```

Entity 的有效房间按以下顺序确定：

```text
1. Entity Registry.area_id 有值
   └─ 直接使用 Entity 自己的 Area

2. Entity Registry.area_id 为空，但存在 device_id
   └─ 使用该 Device 的 area_id

3. Entity 既没有 area_id，也没有 device_id
   └─ 无法确定房间

4. Area 有 floor_id
   └─ 继续归入对应楼层
```

按房间调用 Service 时，HA 的目标解析层先把 `target.area_id` 展开成 Entity：

```text
target.area_id
├─ 找直接分配到这个 Area 的 Entity
├─ 找这个 Area 下的 Device
├─ 找这些 Device 下没有单独 area_id 的 Entity
├─ 合并目标 Entity
├─ 按 domain 与设备能力过滤
└─ 交给全局 Service Registry 的对应处理函数
```

当前实测数据正符合这套关系：

```text
Device: SimuHome Kitchen Refrigerator
├─ device.area_id = living_room_2
└─ Area = Living room

该设备下的 SmartThings Entity
└─ entity.area_id = null
   └─ 通过 device_id 继承 Device 的 Living room
```

因此，`GetLiveContext` 返回实体状态时能够附带 `areas: Living room`。房间来自 Device/Entity Registry，名称或 Entity ID 中的 `Kitchen` 等字样不能作为房间依据。

## 2 SmartThings 怎样建模

SmartThings 的原始模型按“位置 → 设备 → 组件 → 能力 → 属性/命令”组织。Device Profile 描述设备类型应该有哪些 Component 和 Capability，真实 Device 保存实例身份，status 返回各 Component 下 Capability 的当前 Attribute 值。

```text
Location
└─ Device
   ├─ Device Profile                  设备类型与能力模板
   └─ Component                       设备内部功能分区
      └─ Capability                  可复用的能力单元
         ├─ Attribute                 当前状态、范围、单位等数据
         └─ Command                   对设备执行的动作
```

一台冰箱可以同时包含多个 Component：

```text
SmartThings Device: 冰箱
├─ component main
├─ component cooler
├─ component freezer
├─ component icemaker
└─ component onedoor
```

冷藏室目标温度的原始语义如下：

```text
component cooler
└─ capability thermostatCoolingSetpoint
   ├─ attribute coolingSetpoint = 4
   │    当前目标温度
   ├─ attribute coolingSetpointRange = {minimum: 1, maximum: 7, step: 1}
   │    可设置范围与步长
   └─ command setCoolingSetpoint(5)
        把目标温度设置为 5°C
```

这里的 Attribute 是 SmartThings 能力定义中的可读数据项，Command 是同一 Capability 定义的动作。SmartThings 插件收到 status 后读取 Attribute，生成 HA Entity；用户在 HA 修改目标温度时，插件再执行对应的 SmartThings Command。

## 3 SmartThings 进入 HA 后怎样变化

SmartThings 集成把原始 Component 和 Capability 当作来源信息，按功能选择 HA platform。下面是最直接的冰箱映射：

```text
SmartThings 来源
├─ device.device_id
│  └─ HA Device Registry 的 device_id
├─ component cooler + thermostatCoolingSetpoint + coolingSetpoint
│  └─ HA number.fridge_cooler_target_temperature
│     ├─ state ← coolingSetpoint 当前值
│     ├─ attributes ← coolingSetpointRange
│     └─ number.set_value → setCoolingSetpoint(command)
├─ component cooler + temperatureMeasurement + temperature
│  └─ HA sensor.fridge_cooler_temperature
└─ component freezer + thermostatCoolingSetpoint + coolingSetpoint
   └─ HA number.fridge_freezer_target_temperature
```

一次实际动作可以写成：

```text
HA 调用
number.set_value
├─ target: number.fridge_cooler_target_temperature
└─ value: 5

SmartThings 集成
└─ execute_device_command(
     device_id,
     capability = thermostatCoolingSetpoint,
     command = setCoolingSetpoint,
     component = cooler,
     argument = 5
   )
```

关键对应关系如下：

| SmartThings 层 | HA 中的落点 | 说明 |
|---|---|---|
| Device | Device Registry | 保留整机身份、厂商、型号和区域 |
| Component + Capability | 一个或多个 Entity | 由插件选择 `sensor`、`number`、`switch`、`climate` 等 platform |
| Attribute 当前值 | Entity 的 `state` 或 `attributes` | 主业务值通常进入 state，范围/单位/附属值进入 attributes |
| Command | HA Domain Service 的底层处理 | HA 调用统一 Service，插件再转发原始 Capability Command |

`Capability` 与 HA 的 Entity domain 不存在固定一一对应。比如 `thermostatCoolingSetpoint` 在冰箱冷藏室和冷冻室里可以落成 `number`，在其他能力组合中也可以参与 `climate`；插件最终生成什么 Entity，要看 platform 代码和 Capability 组合。

## 4 对研究实现的含义

HA 提供的是跨厂商设备共享的运行接口：整机进 Device Registry，功能面进 Entity Registry，当前值进 State Machine，动作通过 Domain Service 调用。SmartThings 自己的 Component、Capability、Attribute 和 Command 没有消失，它们保留在插件运行数据、Entity 唯一 ID 和命令转发中。

因此，后续 Canonical Capability 与 MCP 接口应当建立在 HA 可观测层之上，同时保留来源 Capability 的绑定信息。这样模型看到的是统一的设备功能面，系统仍能追溯每个功能来自哪个插件、哪个 Component 和哪个 Capability，并用 SmartThings、小米、美的等不同来源验证同一套语义适配是否成立。

## 5 本地证据位置

```text
HA 建模与旧版对照
finally new paper\1024\L4_HomeAssistant与本地插件冰箱建模_v8_20261121.md

HA SmartThings 集成
ha_core_official\core\homeassistant\components\smartthings

冰箱目标温度映射
ha_core_official\core\homeassistant\components\smartthings\number.py

Component/Capability/Command 转发
ha_core_official\core\homeassistant\components\smartthings\entity.py

SmartThings SDK、CLI 与 Edge Drivers
smartthings_platform_sources
```
