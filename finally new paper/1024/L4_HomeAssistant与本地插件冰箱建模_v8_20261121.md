# L4：Home Assistant 与本地插件如何建模冰箱

最后修改：2026-11-21 22:56（Asia/Shanghai）

本文只记录本地源码和运行快照能够证明的内容：HA 怎样组织 Device 与 Entity，以及 44 个本地集成目录中，哪些插件把冰箱暴露成了什么层级。检索时间为 2026-11-21。

## 0. 读图约定

```text
设备 / 温区 / 组件
└─ HA Entity 与来源字段
   [R]      只读
   [R/W]    可读可写
   [W]      只执行，无持久可读状态
   [R?]     有相关字段，但本次源码没有找到稳定写路径
   [E]      事件
   [ADMIN]  管理或高风险动作
```

树中的根节点表示插件的冰箱模型，叶节点表示最终进入 HA 或插件内部接口的对象。`climate` 同时承载当前温度和目标温度时会标成 `[R/W]`；只读设定值会单独标成 `[R]`，避免把字段名称误当成可写能力。

## 1. HA 自身怎样建模

HA Core 没有通用的 Endpoint Registry 或 Cluster Registry。Entity Registry、State Machine、Service Registry 职责不同，运行主线可以串成下面这一条：

```text
插件 / 协议源
  Matter、Xiaomi MIoT、SmartThings、hOn、Home Connect、Miele...
│  提供 DeviceInfo、Entity、状态更新和 Service 处理函数
▼
Config Entry
  来源：插件创建和配置
  作用：建立接入实例
│
▼
Device Registry
  来源：插件上报 DeviceInfo，HA Core 注册
  作用：记录整台设备身份和所属 Area
│
▼
Entity Registry
  来源：插件创建 Entity，HA Core 注册
  作用：记录 entity_id、device_id、area_id、platform
│
▼
State Machine
  来源：插件把设备读数或状态写入，HA Core 保存
  ├─ state
  │    当前主值，例如 number = 5、switch = on
  ├─ attributes
  │    当前附加信息，例如 min、max、step、unit，可以为空
  └─ last_changed / last_updated / context
│
▼
Service Registry
  来源：HA Domain 注册动作，插件提供处理函数
  作用：按 domain + service 找动作，按 entity_id 选目标
│
▼
插件 / Entity 处理函数
  来源：具体插件
  作用：参数校验、协议编码、云端或局域网调用
│
▼
设备状态变化
  来源：真实设备或仿真器
│
└── 插件回读或收到推送后，把新值写回 State Machine
```

冰箱示例：

```text
Entity Registry
└─ number.fridge_target_temperature
   ├─ device_id = refrigerator_device
   └─ area_id = kitchen

State Machine
└─ number.fridge_target_temperature
   ├─ state = 5                      当前目标温度是 5°C
   ├─ attributes
   │  ├─ min = 2                     最低只能设到 2°C
   │  ├─ max = 8                     最高只能设到 8°C
   │  ├─ step = 1                    每次只能加减 1°C
   │  └─ unit = °C                   温度单位是摄氏度

Service Registry
└─ number.set_value
   ├─ target = number.fridge_target_temperature
   └─ value = 6
```

因此这个目标温度的合法取值是 `2、3、4、5、6、7、8`；`attributes` 只是说明当前值和合法范围，真正的写入动作来自 `number.set_value(value)`。

`state` 和 `attributes` 都是当前可读快照；能否写入取决于 Entity 是否存在适用的 Domain Service。不能简单理解成“state 只读、attributes 可改”。

### 1.1 attributes 里常见哪些字段

`attributes` 没有固定枚举，插件可以追加自己的字段；同一个字段也不保证每个 Entity 都有。常见字段可以按下面几类看：

| 类别 | 常见字段 | 含义 |
|---|---|---|
| 显示信息 | `friendly_name`、`icon` | 展示名称和图标 |
| 测量语义 | `device_class`、`state_class`、`unit_of_measurement`、`last_reset` | 表示值的类别、统计方式、单位和累计起点 |
| 能力信息 | `supported_features` | 位掩码形式的能力集合 |
| 数值约束 | `min`、`max`、`step`；climate 常用 `min_temp`、`max_temp`、`target_temp_step` | 允许范围、步长和精度 |
| 枚举选项 | `options`、`hvac_modes`、`fan_modes`、`swing_modes`、`preset_modes`、`source_list`、`event_types` | 可选择的模式、档位、来源或事件类型 |
| 当前业务值 | `current_temperature`、`temperature`、`humidity` | 当前温度、目标温度、湿度 |
| 位置与音量 | `current_position`、`tilt_position`、`percentage`、`volume_level`、`is_volume_muted` | 位置、百分比、音量等实时值 |
| 媒体信息 | `media_title`、`media_artist`、`media_album_name`、`source` | 当前播放内容和输入源 |

例如 target temperature 这个 `number`:

```text
state = 5
attributes = {
  min: 2,
  max: 8,
  step: 1,
  unit_of_measurement: "°C",
  device_class: "temperature"
}
```

需要注意：`last_changed`、`last_updated`、`context` 是 State 对象的外层字段，不属于 `attributes` 字典；`entity_id` 也是 State 的外层标识，不是 attributes。

![从插件来源到 Home Assistant 状态与动作的一条主线](L4_图1_HA建模主线_20261121_2300.png)

运行时 SPEC 指设备加载时，插件根据当前设备的型号或 `urn` 临时获取的能力描述。它说明该型号有哪些服务、属性、动作、事件，以及读写权限、取值范围、枚举和单位；插件再按这份描述动态生成 HA Entity，而不是在源码里预先写死每一种设备型号。

实际可执行的关联来自：

```text
DeviceRegistry.get_devices_for_area_id()
DeviceRegistry.get_devices_for_config_entry_id()
DeviceRegistry.get_devices_for_label()

EntityRegistry.get_entries_for_device_id()
EntityRegistry.get_entries_for_area_id()
EntityRegistry.get_entries_for_config_entry_id()
```

Matter 的 Endpoint、Cluster、Attribute、Command，MIoT 的 Service、Property、Action，SmartThings 的 Component、Capability，只存在于插件内部模型。它们最终会生成 HA Entity，但 HA Core 不保存一份跨插件的冰箱能力树。

## 2. 扫描范围

```text
ha_integration_sources              16 个集成
ha_integration_sources_world        28 个集成
合计                                44 个目录
```

检索 `refrigerator / fridge / freezer / refrigeration / 冷藏 / 冷冻`，排除索引、翻译文件和无关枚举后，共有 13 条可解释路线。

![本地插件里的冰箱建模路线](L4_图2_插件建模路线.svg)

`04_dreame_vacuum` 中的 `REFRIGERATOR = 14` 是清洁对象枚举，不是冰箱接入能力。

## 3. 各插件的冰箱模型

### 3.1 Matter Core

```text
Matter Refrigerator / TemperatureControlledCabinet
└─ Endpoint
   ├─ TemperatureMeasurement
   │  └─ sensor current_temperature                         [R]
   ├─ TemperatureControl
   │  ├─ number target_temperature  → SetTemperature         [R/W]
   │  ├─ min_temperature / max_temperature                    [R]
   │  └─ select target_temperature_level → SetTemperature     [R/W]
   ├─ RefrigeratorAndTemperatureControlledCabinetMode
   │  └─ select mode                                         [R/W]
   ├─ RefrigeratorAlarm
   │  └─ binary_sensor door_open                             [R]
   └─ OnOff
      └─ switch power                                        [R/W] 若设备实现
```

这棵树从 Matter 的 Endpoint 开始。当前温度来自 Measurement，目标温度由 TemperatureControl 生成 `number` 或 `select`，真正执行写入的是 `SetTemperature` Command；门开告警只读，OnOff 是否出现取决于设备是否实现对应 Cluster。

源码：`ha_integration_sources/01_matter_core/integration/`。目标温度 Entity 的写操作最终回到 Matter Command。

### 3.2 Xiaomi Home

```text
Device refrigerator_01
├─ fresh zone
│  ├─ sensor current_temperature                           [R]
│  └─ number target_temperature  → number.set_value          [R/W]
├─ freezer zone
│  ├─ sensor current_temperature                           [R]
│  └─ number target_temperature  → number.set_value          [R/W]
├─ select mode                    options: 手动/智能/假日/速冷/速冻
│                                                            [R/W]
├─ sensor door_warning / fault_code                         [R]
├─ event door_open                                          [E]
├─ sensor compressor_speed                                  [R]
└─ button factory_reset                                     [ADMIN]
```

米家冰箱按温区展开。`fresh` 和 `freezer` 各有当前温度 `sensor` 与目标温度 `number`；模式是带枚举选项的 `select`，门警是只读 `sensor`/`event`，恢复出厂是管理和高风险动作。

当前本地米家冰箱由运行时 MIoT-SPEC 生成，共 12 个 HA Entity。插件源码中的 22 个 `viomi.fridge.*` 是局域网 profile 排除表，不是冰箱支持白名单。

### 3.3 Midea AC LAN

```text
Device type 0xCA · Refrigerator
├─ fresh zone
│  ├─ sensor current_temperature                           [R]
│  └─ sensor setting_temperature                           [R]
├─ freezer zone
│  ├─ sensor current_temperature                           [R]
│  └─ sensor setting_temperature                           [R]
├─ flex zone / right flex zone
│  ├─ sensor current_temperature                           [R]
│  └─ sensor setting_temperature                           [R]
├─ binary_sensor refrigerator/freezer/bar/flex door         [R]
├─ binary_sensor door_overtime                              [R]
└─ sensor energy_consumption                                [R]
```

美的这棵树里的温度值全部落在 `sensor`，包括 `setting_temperature`。因此它虽然表达了设定温度，却没有可写的 `number` 或 `climate` 目标温度入口；门状态和能耗同样是只读。

`setting_temperature` 当前映射为只读 `sensor`；`set_attribute()` 为空实现，本次快照没有 HA 写温路径。

### 3.4 Tuya Core

```text
Device category = bx · Refrigerator
└─ runtime DPCode / status_range
   ├─ 只读 DP → sensor / binary_sensor                       [R]
   ├─ 可写数值 DP → number                                   [R/W]
   ├─ 可写枚举 DP → select                                   [R/W]
   └─ 可写布尔 DP → switch                                   [R/W]
```

涂鸦树不能预先写死温区，因为源码只识别“冰箱类别”`bx`。最终到底出现当前温度、目标温度、模式还是门状态，要看产品实际返回的 DPCode、范围和类型。

本地快照只识别冰箱类别 `bx`，没有找到通用冰箱温区表。具体结构由当前产品上报的 DP 决定。

### 3.5 hOn

```text
Device type REF · Fridge
├─ fresh zone
│  ├─ climate fridge  current + target                       [R/W]
│  ├─ number target_temperature                              [R/W]
│  ├─ sensor current_temperature                             [R]
│  └─ binary_sensor door_status                              [R]
├─ freezer zone
│  ├─ climate freezer current + target                       [R/W]
│  ├─ number target_temperature                              [R/W]
│  ├─ sensor current_temperature                             [R]
│  └─ binary_sensor door_status                              [R]
├─ MyZone zone · 可选
│  └─ climate / number                                      [R/W]
├─ switch auto_set                                           [R/W]
├─ binary_sensor holiday / super_cool / super_freeze         [R]
└─ sensor error                                             [R]
```

一台 hOn 冰箱包含 fresh、freezer 和可选的 MyZone 温区。每个温区同时有 `climate` 和 `number` 两个目标温度入口，当前温度单独放在 `sensor`；门状态和速冷/速冻状态是只读，Auto-Set 是开关。

同一目标温区同时有 `climate` 和 `number`，两者指向重叠能力。

### 3.6 Haier Uhome

```text
Device · 动态数字模型
├─ readable attribute
│  └─ sensor / binary_sensor / select                       [R]
├─ writable STEP attribute
│  └─ number                                                [R/W]
├─ writable LIST attribute
│  └─ select                                                [R/W]
├─ writable boolean attribute
│  └─ switch                                                [R/W]
└─ one-way boolean command
   └─ button                                                [W]
```

海尔 Uhome 没有固定冰箱树，而是先看云端属性的类型和读写权限：只读属性变 `sensor`/`binary_sensor`，可写数值变 `number`，枚举变 `select`，布尔值变 `switch`，单向命令变 `button`。

插件没有固定冰箱 Entity 树。冷藏、冷冻、当前温度和目标温度必须从当前账号返回的 `devdigitalmodels` attributes 中确认。

### 3.7 GE SmartHQ

```text
Device refrigerator
├─ freshfood
│  ├─ select fresh_food_setpoint                            [R/W]
│  └─ binary_sensor door                                   [R]
├─ freezer
│  ├─ select freezer_setpoint                               [R/W]
│  └─ binary_sensor door                                   [R]
├─ icemaker
│  ├─ select mode                                           [R/W]
│  └─ switch on_off                                         [R/W]
├─ water filter
│  ├─ sensor status                                         [R]
│  └─ button reset                                          [W]
└─ firmware / RSSI                                          [ADMIN]
```

GE 用 freshfood、freezer、icemaker 等子部件组织一台冰箱。Fresh Food 和 Freezer 的设定温度目前映射成离散 `select`，门状态只读；制冰机模式和开关可写，滤芯状态只读，固件和信号诊断不应当作普通设备能力。

当前 `select.py` 把可写温度 service 映射为离散 `select`。当前温度和可选温区取决于设备返回的 service 数据。

### 3.8 Home Connect

```text
Device Fridge / Freezer / FridgeFreezer
├─ refrigerator
│  ├─ number setpoint_temperature                            [R/W]
│  └─ binary_sensor door                                    [R]
├─ freezer
│  ├─ number setpoint_temperature                            [R/W]
│  └─ binary_sensor door                                    [R]
├─ chiller / bottle cooler / wine compartment · 可选
│  ├─ number setpoint_temperature                            [R/W]
│  └─ binary_sensor door                                    [R]
├─ switch freezer_super_mode                                [R/W]
├─ switch refrigerator_super_mode                           [R/W]
├─ switch eco / sabbath / vacation / fresh                   [R/W]
├─ switch internal_light / external_light / dispenser        [R/W]
└─ sensor door_alarm / temperature_alarm                     [R]
```

Home Connect 按冷藏室、冷冻室、瓶柜、酒柜等温区展开。目标温度是 `number`，门状态和告警只读，Super、Eco、Vacation、Sabbath 等模式是 `switch`。

本次检索的 Entity Description 中，目标温度、门、模式和告警明确；当前温度没有稳定找到。

### 3.9 LG ThinQ 官方

```text
Device Type REFRIGERATOR
├─ number target_temperature                                [R/W]
├─ binary_sensor door                                       [R]
├─ binary_sensor eco_friendly / power_save / sabbath         [R]
├─ switch express_mode                                      [R/W]
├─ switch express_fridge                                    [R/W]
├─ select fresh_air_filter                                  [R/W]
├─ sensor fresh_air_filter / filter_remaining               [R]
├─ sensor water_filter_*                                    [R]
└─ event notification                                       [E]
```

LG 官方插件把普通冰箱建模成目标温度 `number`、门和模式状态 `binary_sensor`、Express 模式开关、滤芯状态与通知事件。当前温度在本次源码映射中没有稳定入口。

官方插件的普通冰箱映射能明确看到目标温度 `number`、门状态和模式开关；本次源码没有找到普通冰箱当前温度的主映射。

### 3.10 smartthinq_sensors

```text
Device Type REFRIGERATOR
├─ climate fridge
│  ├─ current_temperature                                    [R]
│  └─ target_temperature                                    [R/W]
├─ climate freezer
│  ├─ current_temperature                                    [R]
│  └─ target_temperature                                    [R/W]
├─ sensor fridge_temp                                       [R]
├─ sensor freezer_temp                                      [R]
├─ binary_sensor door_open                                  [R]
├─ switch eco_friendly                                      [R/W]
├─ switch express_fridge                                    [R/W]
├─ switch express_mode                                      [R/W]
├─ switch ice_plus                                          [R/W]
└─ sensor filter_remaining                                  [R]
```

旧版 SmartThinQ 直接为冷藏室和冷冻室各建一个 `climate`。每个 climate 同时提供当前温度和目标温度，另外还有独立的当前温度 sensor、门状态、速冷/速冻开关和滤芯状态。

一台 Device 对应两个 `climate` 温区，同时保留两个独立的当前温度 `sensor`。

### 3.11 Miele

```text
Device FRIDGE / FREEZER / FRIDGE_FREEZER
├─ zone 1
│  ├─ climate thermostat
│  │  ├─ current_temperature                                 [R]
│  │  └─ target_temperature                                 [R/W]
│  └─ sensor state_temperature_1                             [R]
├─ zone 2 · 组合冰箱可能支持
│  ├─ climate thermostat2
│  └─ sensor state_temperature_2                             [R]
├─ zone 3 · 酒柜等可能支持
│  ├─ climate thermostat3
│  └─ sensor state_temperature_3                             [R]
├─ switch supercooling                                      [R/W]
├─ switch superfreezing                                     [R/W]
└─ select fridge_freezer_mode                               [R/W]
```

Miele 按 zone 1、2、3 展开，每个 zone 的 `climate` 同时承载当前温度和目标温度，并另有一个当前温度 `sensor`。超冷、超冻和模式分别落在 `switch` 和 `select`。

温区号、当前温度、目标温度都来自同一套 Miele Device 数据。

### 3.12 SmartThings

```text
Device
├─ component cooler
│  ├─ sensor current_temperature                            [R]
│  ├─ number target_temperature                             [R/W]
│  └─ binary_sensor door                                    [R]
├─ component freezer
│  ├─ sensor current_temperature                            [R]
│  ├─ number target_temperature                             [R/W]
│  └─ binary_sensor door                                    [R]
├─ component onedoor
│  └─ number target_temperature                             [R/W]
└─ capability refrigerationSetpoint
   └─ sensor refrigeration_setpoint                         [R]
```

SmartThings 的 `cooler`、`freezer`、`onedoor` 是设备内部 component。冷藏和冷冻通常在各自的 component 下生成当前温度 sensor、目标温度 number 和门状态 binary_sensor；`refrigerationSetpoint` 则是另一个只读温度项。

component 是 SmartThings 内部的功能分区；进入 HA 后，component 信息主要保留在 Entity 命名和唯一 ID 中。

### 3.13 Whirlpool

```text
Device Refrigerator
└─ select temperature_level
   ├─ option: -4                                           [R/W]
   ├─ option: -2                                           [R/W]
   ├─ option: 0                                            [R/W]
   ├─ option: 3                                            [R/W]
   └─ option: 5                                            [R/W]
```

惠而浦目前只暴露一个离散温度档位 `select`，选项是 -4、-2、0、3、5°C。源码没有展开独立的冷藏当前温度、冷冻目标温度、门状态或制冰机。

本地源码只找到离散温度档位 `select`，没有找到独立冷藏当前温度、冷冻目标温度、门状态或制冰机 Entity。

## 4. 横向结果

```text
同一个“冷藏目标温度”
├─ Matter             number → SetTemperature
├─ Xiaomi             number.set_value
├─ Midea              sensor                  [R]
├─ hOn                number + climate        [R/W]
├─ Home Connect       number                  [R/W]
├─ GE SmartHQ         select                  [R/W]
├─ LG 官方            number                  [R/W]
├─ smartthinq_sensors climate                 [R/W]
├─ Miele              climate                 [R/W]
├─ SmartThings        number                  [R/W]
├─ Whirlpool          select                  [R/W]
└─ Tuya               runtime DP              由实例决定
```

源码能直接确认的事实是：同一语义跨插件会落在不同 HA Domain，写路径和可写性由具体插件决定；不能仅凭 Entity 名称或 Domain 推断跨插件统一能力。

## 5. HA 当前实际聚合到哪里

![Home Assistant 当前实际提供的聚合结果](L4_图3_HA实际聚合结果.svg)

### 5.1 Registry 聚合

```text
Config Entry → Device
  DeviceRegistry.get_devices_for_config_entry_id()

Area → Device
  DeviceRegistry.get_devices_for_area_id()

Device → Entity
  EntityRegistry.get_entries_for_device_id()

Area → Entity
  EntityRegistry.get_entries_for_area_id()

Label → Device / Entity
  Device 和 Entity Registry 各自的 label 索引
```

Device 和 Entity 保存 `area_id`，Area 保存 `floor_id`、aliases、labels。没有 Capability Registry。

### 5.2 Assist 聚合

`homeassistant/helpers/llm.py` 中 `_get_exposed_entities()` 的实际流程：

```text
遍历暴露给 Assist 的 Entity
  ↓
查 EntityRegistry
  ↓
用 entity.device_id 查 DeviceRegistry
  ↓
优先取 Entity.area_id，否则取 Device.area_id
  ↓
生成按 entity_id 索引的上下文
```

单个 Entity 输出：

```text
names / domain / state / areas / attributes
```

attributes 有固定白名单，包括 `temperature`、`current_temperature`、`humidity`、`brightness`、`unit_of_measurement`、`device_class` 等。

### 5.3 GetLiveContext 与 MCP

`GetLiveContext` 在 exposed entities 上按 `name / area / domain` 过滤，再返回 Entity 列表。MCP Resource：

```text
homeassistant://assist/context-snapshot
  → GetLiveContext
```

`components/mcp_server/server.py` 只投影选中的 LLM API 的 prompt、tools 和 resources，没有额外生成冰箱温区或 Capability 树。

### 5.4 当前边界

```text
源码能提供
  Device / Entity / Area / Config Entry / Label 关系
  暴露 Entity 的当前 state
  固定白名单内的 attributes
  Entity 级实时上下文

源码没有提供
  冰箱整机 Capability 对象
  冷藏 / 冷冻温区统一语义
  跨 Entity 自动能力组合
  统一写后回读验证
```

## 6. 证据边界

已核验：

```text
44 个本地集成目录已扫描
13 条路线有可解释的冰箱相关证据
HA 注册表、Assist 和 MCP Server 的关键源码路径已核对
当前米家冰箱的 12 个 Entity 有运行时快照依据
```

未执行：

```text
没有安装并运行全部 44 个插件
没有对每个品牌调用真实冰箱
没有验证远端最新版本与本地快照的差异
```
