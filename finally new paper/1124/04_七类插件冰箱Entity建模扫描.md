# 04：七类插件冰箱 Entity 建模扫描

最后修改：2026-11-24 21:30（Asia/Shanghai）

本文从 HA 插件源码反推冰箱会暴露成哪些 Entity。HA Core 本身没有统一的“冰箱模型”，它只认识 `sensor`、`number`、`select`、`switch`、`binary_sensor`、`event` 等 Domain；冰箱结构完全由导入插件在运行时生成。

本轮选择七类代表性路线：

```text
1. SmartThings        Component + Capability
2. Xiaomi Home        运行时 MIoT-SPEC
3. Midea AC LAN       固定设备类型 0xCA + 属性表
4. Tuya Core          运行时 DPCode / 产品类别 bx
5. hOn                设备类型 REF + 温区和功能项
6. Home Connect       云端 Setting / Status 能力描述
7. LG ThinQ           固定 DeviceType.REFRIGERATOR 映射
```

当前只有 SmartThings 和小米冰箱可以直接读取真实 HA 实例；其余五类根据本地源码推断，不能声称当前账号已经生成对应 Entity。

## 1 七类横向总表

| 插件 | 冰箱识别依据 | Entity 生成方式 | 当前可确定的冰箱 Entity 面 | 写入能力 |
|---|---|---|---|---|
| SmartThings | Device 内 Component 与 Capability | 插件 platform 代码按 Capability 创建 Entity | 当前实机 16 条 | `number` 目标温度、`switch` 制冰功能 |
| Xiaomi Home | 运行时 MIoT-SPEC | Property / Action 映射为 HA Entity | 当前实机 12 条 | 2 个 `number`、1 个 `select`、1 个 `button` |
| Midea AC LAN | 设备类型 `0xCA = Refrigerator` | 固定 17 条 Entity Description | 源码定义 17 条 | 当前快照没有写入实现 |
| Tuya Core | 产品类别 `bx = Refrigerator` | 按运行时 DPCode、类型、权限动态生成 | 无法脱离具体产品确定数量 | 取决于 DP 是否可写 |
| hOn | 设备类型 `REF = Fridge` | Fridge / Freezer / MyZone 模板 | 随温区和型号变化 | `climate` / `number` / `switch` |
| Home Connect | 家电类型与云端 Setting | 温区、门、模式描述按支持项生成 | 随型号变化，包含多温区与多门 | `number` 与模式 `switch` |
| LG ThinQ | `DeviceType.REFRIGERATOR` | 固定描述表，再按设备属性过滤 | 普通冰箱模板最多约 16 条描述 | `number`、`switch`、`select` |

冰箱能力在七类插件中并没有统一 Domain：

```text
目标温度可能落成
├─ number
├─ select
├─ climate
└─ 只读 sensor

当前温度可能落成
├─ sensor
├─ climate.current_temperature
└─ 不存在

门状态可能落成
├─ binary_sensor
├─ enum sensor
├─ event
└─ 不存在
```

## 2 SmartThings：Component + Capability

证据等级：当前 HA 实机已验证。

当前 `SimuHome Kitchen Refrigerator` 在 HA 中生成 16 条 Entity：

```text
binary_sensor × 3
├─ 冰箱门
├─ 冷冻室门
└─ CoolSelect+ 门

number × 2
├─ 冰箱目标温度
└─ 冷冻室目标温度

sensor × 9
├─ 冰箱当前温度
├─ 冷冻室当前温度
├─ 温度
├─ 制冷设定点
├─ 电力
├─ 功率对应能量
├─ 能量差异
├─ 节能
└─ 其他能耗值

switch × 2
├─ Cubed Ice
└─ Ice Bites
```

源码上的主映射链：

```text
SmartThings component
└─ thermostatCoolingSetpoint
   ├─ coolingSetpoint       → HA number.state
   ├─ coolingSetpointRange  → HA number.attributes
   └─ setCoolingSetpoint    → HA number.set_value

component + temperatureMeasurement
└─ temperature              → HA sensor

component + contactSensor
└─ contact                  → HA binary_sensor
```

SmartThings 原生的 `cooler`、`freezer`、`onedoor` 等 Component 不会成为 HA Device；它们进入 Entity 名称和 `unique_id`，最终形成同一台 HA Device 下的多条功能 Entity。

## 3 Xiaomi Home：运行时 MIoT-SPEC

证据等级：当前 HA 实机已验证。

当前米家对开门冰箱型号：

```text
manufacturer = 6小米大家电-对接奥玛
model        = midjd6.fridge.6101
```

实际生成 12 条 Entity：

```text
number × 2
├─ 冷藏室设定温度           当前值 4°C
└─ 冷冻室设定温度           当前值 -17°C

select × 1
└─ 冰箱模式                 当前值 手动

sensor × 6
├─ 冷藏室温度               当前值 2°C
├─ 冷冻室温度               当前值 -20°C
├─ 室内环境温度             当前值 25°C
├─ 冰箱故障位图             当前值 0
├─ 门未关提醒               当前值 无
└─ 压缩机转速               当前值 0

sensor × 1
└─ 开门报警事件状态

event × 1
└─ 门开提醒

button × 1
└─ 恢复出厂设置
```

小米的结构由运行时 MIoT-SPEC 决定。插件按 Property 类型和读写权限生成 `sensor`、`number`、`select`、`event`、`button`；当前设备没有独立 `binary_sensor` 冰箱门，而是使用 enum sensor 和 event 表达门状态。

本地源码中的多个 `viomi.fridge.*` 字符串属于局域网 profile 定义，不是当前云接入冰箱的能力白名单。

## 4 Midea AC LAN：固定设备类型 0xCA

证据等级：源码已确认；当前没有 Midea 实机接入。

源码明确识别：

```text
device_type = 0xCA
name        = Refrigerator
```

`0xCA` 固定声明 17 条 Entity Description：

```text
binary_sensor × 8
├─ Refrigerator Door
├─ Refrigerator Door Overtime
├─ Freezer Door
├─ Freezer Door Overtime
├─ Flex Door
├─ Flex Zone Door
├─ Bar Door
└─ Bar Door Overtime

sensor × 9
├─ Refrigerator Actual Temperature
├─ Refrigerator Setting Temperature
├─ Freezer Actual Temperature
├─ Freezer Setting Temperature
├─ Flex Zone Actual Temperature
├─ Flex Zone Setting Temperature
├─ Right Flex Zone Actual Temperature
├─ Right Flex Zone Setting Temperature
└─ Energy Consumption
```

这里有两个容易误判的点：

```text
1. 设备识别是类型 0xCA，不是某个零售型号白名单
   插件运行时会从云端读取 productModel / model

2. Setting Temperature 被映射成只读 sensor
   MideaCA 的 set_attribute() 当前是空实现
   因此这份源码没有生成可写 number 温度入口
```

所以“美的有明确相关型号”的准确表述是：源码明确支持 `0xCA` 冰箱类型，并能读取具体产品型号；它没有在源码内列出所有可支持的零售型号。

## 5 Tuya Core：运行时 DPCode

证据等级：源码已确认；当前没有 Tuya 实机接入。

Tuya 只明确冰箱产品类别：

```text
DeviceCategory.BX = "bx"
含义 = Refrigerator
```

它不提供固定的冷藏室、冷冻室 Entity 表。插件根据设备上报的 DPCode、DP 类型和读写权限动态生成：

```text
Device category bx
└─ runtime status_range / DPCode
   ├─ 只读布尔 DP       → binary_sensor
   ├─ 只读数值 DP       → sensor
   ├─ 只读枚举 DP       → enum sensor
   ├─ 可写布尔 DP       → switch
   ├─ 可写数值 DP       → number
   └─ 可写枚举 DP       → select
```

脱离具体 Tuya 产品时，无法准确回答“冰箱会有几个 Entity”。同一 `bx` 类别下，不同厂商的 DPCode 可以完全不同。

## 6 hOn：设备类型 REF 与温区模板

证据等级：源码已确认；当前没有 hOn 实机接入。

源码识别：

```text
device type REF = Fridge
```

冰箱 Entity 模板：

```text
hOn REF
├─ climate: Fridge
├─ climate: Freezer
└─ climate: MyZone                     可选

├─ number: Fridge Temperature
├─ number: Freezer Temperature
└─ number: MyZone Temperature          可选

├─ sensor: Temperature Fridge
├─ sensor: Temperature Freezer
├─ binary_sensor × 2: Fridge Door 1/2  取决于型号
├─ binary_sensor × 2: Freezer Door 1/2 取决于型号
├─ binary_sensor: Super Cool
├─ binary_sensor: Super Freeze
└─ binary_sensor/switch: Auto Set
```

同一温区可能同时出现 `climate` 与 `number` 两个目标温度入口。它们表达重叠能力，但 HA 不自动合并，Capability 适配层需要把它们绑定到同一个 Canonical `target_temperature[zone]`。

## 7 Home Connect：温区、门与模式描述

证据等级：源码已确认；当前没有 Home Connect 实机接入。

源码为制冷设备配置了多类描述：

```text
number
├─ Refrigerator Setpoint Temperature
├─ Freezer Setpoint Temperature
├─ Bottle Cooler Setpoint Temperature
├─ Chiller Left / Common / Right Setpoint Temperature
└─ Wine Compartment 1 / 2 / 3 Setpoint Temperature

binary_sensor
├─ Bottle Cooler Door
├─ Chiller / Left / Right Door
├─ Flex Compartment Door
├─ Freezer Door
├─ Refrigerator Door
└─ Wine Compartment Door

switch
├─ Freezer Super Mode
├─ Refrigerator Super Mode
├─ Eco Mode
├─ Sabbath Mode
├─ Vacation Mode
├─ Fresh Mode
├─ Dispenser Enabled
└─ Door Assistant
```

具体一台冰箱只生成它实际支持的温区、门和 Setting。Home Connect 源码对目标温度有明确 `number`，对门和模式主要是只读或开关；本次源码没有找到稳定统一的当前温度 Entity。

## 8 LG ThinQ：固定 DeviceType 模板

证据等级：源码已确认；当前没有 LG 实机接入。

普通冰箱使用固定映射：

```text
DeviceType.REFRIGERATOR
├─ number × 1
│  └─ Target Temperature
├─ binary_sensor × 4
│  ├─ Door
│  ├─ Eco Friendly
│  ├─ Power Save
│  └─ Sabbath Mode
├─ switch × 3
│  ├─ Express Mode
│  ├─ Rapid Freeze
│  └─ Express Fridge
├─ select × 1
│  └─ Fresh Air Filter
└─ sensor × 7
   ├─ Fresh Air Filter
   ├─ Fresh Air Filter Remaining
   ├─ Water Filter Used Time
   ├─ Water Filter State
   └─ Water Filter 1 / 2 / 3 Remaining
```

固定映射表列出“可能支持”的 Entity Description，插件仍会按设备返回的属性过滤。普通 LG 冰箱源码没有稳定的冷藏室、冷冻室当前温度入口，目标温度只有一个 `number`。

## 9 对冰箱 Capability 建模的直接结论

七类插件在 HA 中生成的是不同 Entity 组合，但其语义可以归并到少量 Canonical Capability：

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

厂商差异主要在接线方式：

```text
SmartThings   capability → HA Entity
Xiaomi        MIoT property/action → HA Entity
Midea         device type 0xCA attribute → HA Entity
Tuya          DPCode → HA Entity
hOn           device template → climate/number/sensor
Home Connect  setting/status → number/binary_sensor/switch
LG ThinQ      device type property map → HA Entity
```

因此，冰箱建模必须先保存“Canonical Capability → 实际 Entity”的绑定，再判断每台设备有哪些温区、门和执行能力。不能从 HA Entity 名称直接推断冰箱结构，也不能假定所有插件的目标温度都会生成 `number`。

## 10 本地源码位置

```text
SmartThings
ha_core_official\core\homeassistant\components\smartthings

Xiaomi Home
ha_integration_sources\13_xiaomi_home_custom\integration

Midea AC LAN
ha_integration_sources\14_midea_ac_lan_hacs\integration

Tuya Core
ha_integration_sources\06_tuya_core\integration

hOn
ha_integration_sources_world\hacs\01_hon\custom_components\hon

Home Connect
ha_core_official\core\homeassistant\components\home_connect

LG ThinQ
ha_integration_sources_world\official_core\lg_thinq
```

旧版十三类插件横向梳理见：

```text
finally new paper\1024\L4_HomeAssistant与本地插件冰箱建模_v8_20261121.md
```
