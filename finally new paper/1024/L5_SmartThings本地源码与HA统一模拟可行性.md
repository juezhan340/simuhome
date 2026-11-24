# L5：SmartThings 本地源码与 HA 统一模拟可行性

最后修改：2026-11-22 15:17（Asia/Shanghai）

本文回答一个很具体的问题：当前下载到本地的 SmartThings/Samsung 源码，能不能承担我们自己的设备状态机，并把虚拟冰箱等设备送进 Home Assistant，再由我们的命令层统一控制。文中的“已验证”只指本地源码、本地 CLI 或可复核的官方资料能够直接证明；“待账号验证”不会被写成已经跑通。

## 0 先给结论

```text
能够做到
├─ SmartThings CLI 可以创建云端虚拟冰箱
├─ 虚拟设备可以按 Component / Capability / Attribute 注入状态
├─ HA 官方 smartthings 集成可以读取同一 SmartThings Location 下的设备
└─ 因此 CLI 创建的虚拟设备有一条进入 HA 的云端链路

不适合直接承担
├─ 家庭环境演化
├─ 虚拟时间
├─ 房间之间的因果传播
├─ 多设备联动与任务状态
└─ 完全离线、可重复、可审计的仿真内核

推荐形态
├─ 本地状态机继续作为唯一真值源
├─ MQTT Discovery 继续作为 HA 的主接入路径
├─ SmartThings 作为第二套语义投影与兼容性验证路径
└─ SmartThings CLI 用于实验搭建，连续 adapter 优先调用 core SDK
```

这里需要区分两个东西。SmartThings CLI 能操作设备对象、发命令和注入事件，CLI 本身没有时钟循环、环境模型和家庭仿真内核。SmartThings HA plugin 能把云端的设备能力和状态映射成 HA Entity，它也不负责仿真。

## 1 本地已下载源码能提供什么

源码位置：

```text
D:\D_coderesource\simuhome\smartthings_platform_sources
```

| 本地目录 | 能支持的工作 | 当前限制 |
|---|---|---|
| `smartthings-cli` | 登录、列设备、读状态、执行命令、创建和删除虚拟设备、发送虚拟设备事件 | 依赖 SmartThings Cloud 账号；没有家庭环境仿真循环 |
| `smartthings-core-sdk` | 把 CLI 中的操作写成 TypeScript adapter；支持 `createStandard`、`createEvents`、设备命令和设备查询 | 仍是 SmartThings API 客户端 |
| `SmartThingsEdgeDrivers` | 提供公开 Device Profile、Fingerprint、Lua Driver 和 Matter 集成测试；包含 `refrigerator-freezer` | Edge Driver 运行在 SmartThings Hub；测试模拟不等于可接入 HA 的完整设备模拟器 |
| `ioter` | Matter/Thread 设备模拟器，可在 Linux PC 上用 RCP dongle 创建部分 Matter 设备 | 官方支持列表没有冰箱、洗衣机或洗碗机；需要 Ubuntu、蓝牙、Thread RCP 和已入网 SmartThings Hub/Station |
| `st-device-sdk-c-ref` | C 设备端 SDK，示例里有 `temperatureMeasurement`、`thermostatCoolingSetpoint` 等 Capability，可接收命令并上报属性 | 示例面向 ESP32、BL602、BK7236 等设备；没有现成冰箱应用，也没有直接可跑的 Windows 家电模拟器 |
| `st-schema-connectors` | 云到云连接器示例，可把外部服务映射成 SmartThings 设备 | 需要公开 HTTPS 服务、OAuth 和 SmartThings Cloud 接入流程，适合成熟服务，不适合作为第一版本地仿真 |

本地 CLI 已编译，版本是 `3.0.1`，提交为 `27581cf266026bfa3dc6fd2ef0fe40db13a875e8`。查询设备命令时，CLI 会开始 SmartThings 登录，说明后续设备操作需要账号上下文：

```text
$ node dist\src\run.js devices --json
- Logging In
```

## 2 CLI 的虚拟冰箱与“本地执行”边界

标准原型位于：

```text
smartthings-cli\src\lib\command\util\virtualdevices.ts
```

其中公开了以下原型：

```text
VIRTUAL_SWITCH
VIRTUAL_DIMMER_SWITCH
VIRTUAL_BUTTON
VIRTUAL_CAMERA
VIRTUAL_COLOR_BULB
VIRTUAL_CONTACT_SENSOR
VIRTUAL_DIMMER
VIRTUAL_GARAGE_DOOR_OPENER
VIRTUAL_LOCK
VIRTUAL_METERED_SWITCH
VIRTUAL_MOTION_SENSOR
VIRTUAL_MULTI_SENSOR
VIRTUAL_PRESENCE_SENSOR
VIRTUAL_REFRIGERATOR
VIRTUAL_RGBW_BULB
VIRTUAL_SIREN
VIRTUAL_THERMOSTAT
```

`VIRTUAL_REFRIGERATOR` 确实存在。CLI 原文只声明原型 ID，设备最终解析出的 Component 和 Capability 由 SmartThings 服务端返回，不能从本地 CLI 源码完整推出当前账号中的最终型号结构。

更关键的限制在 `--local`：

```text
本地执行原型
├─ Switch              VIRTUAL_SWITCH
└─ Dimmer Switch       VIRTUAL_DIMMER_SWITCH

云端执行原型
├─ Refrigerator        VIRTUAL_REFRIGERATOR
├─ Thermostat          VIRTUAL_THERMOSTAT
├─ Contact Sensor      VIRTUAL_CONTACT_SENSOR
├─ Motion Sensor       VIRTUAL_MOTION_SENSOR
└─ 其余标准原型
```

也就是说，冰箱虚拟设备当前走 SmartThings Cloud。`--local` 需要 SmartThings Hub，而且本地执行原型表里只有开关和调光开关。

创建和检查虚拟冰箱的基本命令如下；`--environment china` 用于选择中国区环境：

```powershell
cd D:\D_coderesource\simuhome\smartthings_platform_sources\smartthings-cli

node dist\src\run.js --environment china virtualdevices:create-standard `
  -N "SimuHome Kitchen Refrigerator" `
  -T VIRTUAL_REFRIGERATOR `
  -l "<location-id>"

node dist\src\run.js --environment china devices -j
node dist\src\run.js --environment china devices:status "<device-id>" -j
node dist\src\run.js --environment china devices:presentation "<device-id>" -j
```

创建后必须先读 `devices -j` 和 `devices:status -j`。这两步会给出实际 `component`、`capability`、`attribute` 和单位，后续事件注入和 HA 实体判断都应以结果为准。

注入状态的命令格式是：

```text
virtualdevices:events <device-id> "[<component>]:<capability>:<attribute>" <value> <unit>
```

例如命令形状是：

```powershell
node dist\src\run.js --environment china virtualdevices:events `
  "<device-id>" `
  "freezer:thermostatCoolingSetpoint:coolingSetpoint" `
  -18 C
```

这个示例中的 `freezer` 和 `thermostatCoolingSetpoint` 不能直接假定为当前原型不变的结构，执行前要用设备状态输出替换成真实字段。

CLI 的控制接口是设备命令，格式为：

```text
devices:commands <device-id> "[<component>]:<capability>:<command>([<arguments>])"
```

例如：

```powershell
node dist\src\run.js --environment china devices:commands `
  "<device-id>" `
  "freezer:thermostatCoolingSetpoint:setCoolingSetpoint(-18)"
```

## 3 CLI 与 HA SmartThings 插件实际怎样连接

HA 官方集成源码位于：

```text
D:\D_coderesource\simuhome\ha_core_official\core\homeassistant\components\smartthings
```

`manifest.json` 标明：

```text
integration_type: hub
iot_class: cloud_push
requirements: pysmartthings==4.0.1
```

初始化流程已经能在源码中串成一条完整链路：

```text
HA 添加 SmartThings 集成
│
├─ OAuth 授权
├─ 创建 SmartThings Cloud subscription
├─ client.subscribe(...) 持续接收事件
├─ client.get_devices()
├─ client.get_device_status(device_id)
├─ client.get_device_health(device_id)
│
▼
Device Registry
└─ 一个 SmartThings Device
   │
   ▼
Entity 平台按 Component + Capability 生成 HA Entity
├─ sensor
├─ binary_sensor
├─ number
├─ switch
├─ select
└─ ...
```

CLI 和 HA SmartThings plugin 之间没有本地 socket 或进程接口。两者各自连接同一个 SmartThings Cloud 账号和 Location：

```text
SmartThings CLI ────────┐
                        ├── SmartThings Cloud ── 虚拟冰箱
HA smartthings plugin ──┘
        │
        ▼
   HA State Machine / Entity
        │
        ▼
   我们的命令层或 MCP
```

本地 HA 源码没有按 `VIRTUAL` 类型排除设备。`async_setup_entry()` 调用 `client.get_devices()` 后，用 `get_device_status()` 和 `get_device_health()` 构建设备快照；设备类型只在蓝牙追踪器等个别分支中被判断。因此，只要虚拟设备属于同一 Location、具有 `main` 状态并返回可识别的 Capability，它就有机会进入 HA。

“有机会”仍然需要实际账号验证，因为最终 Entity 数量取决于虚拟冰箱真实返回的 Capability。

## 4 Matter 冰箱 Profile 与 HA 映射并不完全对齐

公开的 Matter 冰箱 Profile 位于：

```text
SmartThingsEdgeDrivers\drivers\SmartThings\matter-appliance\profiles\refrigerator-freezer.yml
```

结构是：

```text
refrigerator-freezer
├─ main
│  ├─ mode
│  ├─ contactSensor
│  ├─ firmwareUpdate
│  └─ refresh
├─ refrigerator
│  ├─ mode
│  ├─ temperatureSetpoint
│  ├─ temperatureLevel
│  └─ temperatureMeasurement
└─ freezer
   ├─ mode
   ├─ temperatureSetpoint
   ├─ temperatureLevel
   └─ temperatureMeasurement
```

Matter 层的命令映射在测试文件中可以清楚看到：

```text
mode.setMode("Energy Save")
  → Matter RefrigeratorAndTemperatureControlledCabinetMode.ChangeToMode

temperatureSetpoint.setTemperatureSetpoint(4.0)
  → Matter TemperatureControl.SetTemperature(400)

TemperatureMeasurement.MeasuredValue
  → temperatureMeasurement.temperature
```

这与 HA SmartThings 集成的当前 Entity 映射存在字段差异：

| SmartThings Capability | HA 当前映射 | 对本冰箱模型的影响 |
|---|---|---|
| `thermostatCoolingSetpoint` | `number`；要求组件是 `cooler`、`freezer` 或 `onedoor`，且存在 `coolingSetpointRange` | 标准云端虚拟冰箱若返回此 Capability，可成为可写温度实体 |
| `temperatureMeasurement` | `sensor`；组件筛选条件是 `freezer`、`cooler`、`onedoor`、`cavity-01` | Matter Profile 的 `freezer` 可匹配，`refrigerator` 组件没有对应筛选规则 |
| `temperatureSetpoint` | 在本次检查的 HA SmartThings 实体平台中没有找到映射 | Matter Edge 冰箱的温控设定值不能直接据此得到 HA `number` |
| `refrigerationSetpoint` | `sensor` | 只读温度设定值，不提供 HA 可写温控实体 |
| `mode` | 没有找到冰箱通用 `mode` 到 HA `select` 的通用映射 | Matter Profile 的普通/节能模式不能直接据此得到 HA 模式实体 |
| `contactSensor` | `binary_sensor` | 门状态可成为 HA 门磁类实体 |

这个差异意味着：`SmartThingsEdgeDrivers` 中的 Matter 冰箱源码很适合研究 Matter Cluster 和 Edge Driver 命令翻译，不能仅凭这个 Profile 就宣称“已经得到一套 HA 可读写的完整冰箱”。

更接近 HA 可读写面的候选是 `VIRTUAL_REFRIGERATOR` 云端原型。公开社区记录曾显示该原型在 `main` 和 `freezer` 上使用 `thermostatCoolingSetpoint`，但这是 2022 年的设备实例记录，当前服务端结构仍需用新建设备的状态输出复核。

## 5 CLI 是否适合构造一套状态机

结论是：CLI 可以承载“状态机投影层”，不适合作为状态机核心。

```text
真正需要的仿真状态机
│
├─ 虚拟时间 step(dt)
├─ 房间与环境变量
├─ 设备内部物理过程
├─ 设备之间的因果传播
├─ 人的行为与任务事件
├─ 命令校验、失败与回滚
└─ 轨迹记录与可重复实验

SmartThings CLI 能承担的部分
│
├─ 创建设备对象
├─ 写 Attribute 当前值
├─ 发送设备 Command
├─ 读取设备状态
└─ 提供 HA 可订阅的云端设备面
```

如果让 CLI 或 SmartThings Cloud 承担主状态机，会引入四个研究上的问题。

| 问题 | 具体影响 |
|---|---|
| 云端依赖 | 实验依赖账号、OAuth、网络和第三方服务可用性，断网后不能完整复现 |
| 服务端黑盒 | 标准原型的最终 Component/Capability、命令副作用和枚举约束由 SmartThings 服务端决定 |
| 事件语义分裂 | HA 命令可能更新云端 Attribute，也可能需要显式 `virtualdevices:events`；必须逐设备测定 |
| 环境层缺失 | SmartThings 能表示设备状态，不能自然表达冰箱热负荷、开门导致升温、房间传播和虚拟时间 |

因此更准确的定位是：

```text
本地 SimuHome / 自建状态机
  = 真值源、时间推进、约束校验、轨迹

SmartThings 虚拟设备
  = 一种云端设备投影和后端兼容性测试

HA SmartThings plugin
  = 验证“同一批语义经过 SmartThings 后端后，HA 如何聚合”
```

## 6 推荐的统一模拟结构

当前仓库已经有一条本地仿真链路，直接复用它作为主路径：

```text
SimuHome State Machine
│
├─ 状态：房间、设备、环境变量、虚拟时间
├─ 命令：validate + apply + update environment
└─ 输出：设备状态快照与事件流
   │
   ▼
MQTT Publisher
├─ retained discovery
├─ current state topics
└─ command subscriptions
   │
   ▼
Mosquitto
   │
   ▼
HA MQTT Integration
├─ switch
├─ climate
├─ fan
├─ number / sensor / select
└─ 其他已发布能力
   │
   ▼
HA Service / 我们的 MCP
   │
   └──── command topic ────► MQTT Publisher ────► SimuHome
```

现有实现的源码位置是：

```text
D:\D_coderesource\simuhome\simuhome_mqtt_publisher
D:\D_coderesource\simuhome\deploy\03_沙盒全链路部署.md
```

SmartThings 放在旁路，不改变主实验真值：

```text
                    ┌─ MQTT ─────────► HA MQTT ─────────► 主评测路径
SimuHome State ─────┤
                    └─ Projection ───► SmartThings CLI / Core SDK
                                             │
                                             ▼
                                      SmartThings Cloud
                                             │
                                             ▼
                                   HA SmartThings Integration
                                             │
                                             ▼
                                     兼容性对照路径
```

建议实现的四个模块如下。

| 模块 | 职责 | 输入 | 输出 |
|---|---|---|---|
| `DeviceModel` | 描述设备、组件、能力、属性、命令和约束 | 冰箱 Profile、Capability 表、房型配置 | 可校验的设备定义 |
| `HomeStateMachine` | 推进虚拟时间、处理命令、更新环境与设备状态 | `dt`、命令、当前世界状态 | 新状态、事件列表、错误 |
| `MqttProjection` | 把状态发布为 HA MQTT Discovery 和状态主题，并接收 HA 命令 | 状态快照、事件流、MQTT 命令 | MQTT 消息、回到状态机的命令 |
| `SmartThingsProjection` | 把选定设备映射成 SmartThings Component/Capability，并发送 Attribute Event | 状态快照、设备映射表 | `virtualDevices.createEvents` 或 CLI 调用结果 |

命令回程需要明确选路。主评测命令从 HA MQTT 进入 `MqttProjection`，然后调用 `HomeStateMachine.apply_command()`。兼容性对照命令可以走 HA SmartThings，但若要让它改变本地世界状态，必须额外读取 SmartThings 设备状态或订阅其事件，再同步回 `HomeStateMachine`。这条回程在正式实现前必须验证，不能假定 CLI 的 `devices:commands` 会自动触发一个可由本地进程消费的命令事件。

## 7 最小实验：先验虚拟冰箱，再决定是否扩展

第一阶段使用 SmartThings 账号做设备兼容性试验，不改变当前 MQTT 主链路。

```text
01 登录 China 环境
    node dist\src\run.js --environment china devices -j

02 创建 VIRTUAL_REFRIGERATOR
    virtualdevices:create-standard

03 固化设备事实
    devices -j
    devices:status -j
    devices:presentation -j

04 HA 添加 SmartThings 集成
    使用同一账号与 Location

05 记录 HA 聚合结果
    device registry
    entity registry
    state attributes
    service 是否可调用

06 验证命令副作用
    HA 修改温度
    CLI 查询冷却设定值
    判断是否自动更新状态

07 验证状态注入
    virtualdevices:events
    判断 HA 是否收到 cloud push 更新
```

验收标准应具体落在下面几项，避免只看“设备出现了”：

```text
设备成功进入 HA Device Registry
Component 与 Capability 完整可读
当前温度进入 HA sensor
目标温度若存在，进入 HA number
HA 写目标温度后，ST 状态发生可观测变化
ST 注入温度事件后，HA State Machine 收到更新
房间映射可稳定复现
断网、token 失效、命令失败均有明确错误
```

## 8 最终判断

| 问题 | 判断 |
|---|---|
| 本地源码能否模拟冰箱 | 能模拟其设备语义和部分驱动行为，不能直接得到完整家庭冰箱仿真器 |
| CLI 能否创建虚拟冰箱 | 能，使用 `VIRTUAL_REFRIGERATOR`；走 SmartThings Cloud |
| CLI 能否本地执行冰箱 | 当前 CLI 的本地执行原型只有开关类，不能据此本地执行冰箱 |
| HA plugin 能否看到 CLI 虚拟设备 | 同一个 SmartThings Location 下有机会被发现；当前源码没有 `VIRTUAL` 类型过滤，实际实体由 Capability 决定 |
| CLI 是否适合作为主状态机 | 不适合；适合作为状态投影、命令执行和兼容性测试接口 |
| Edge Driver 能否直接接入 HA | 通过 SmartThings Cloud 和 HA SmartThings 集成可以进入 HA；Matter Profile 的 `temperatureSetpoint` 与 HA 当前映射不对齐 |
| ioter 能否直接补冰箱 | 当前官方设备列表没有冰箱，而且依赖 Linux、Thread RCP 和 SmartThings Hub |
| 推荐方案 | 本地状态机 + MQTT 主接入，SmartThings CLI/Core SDK 作为可选第二投影 |

## 9 证据文件

```text
smartthings_platform_sources\README.md
smartthings_platform_sources\smartthings-cli\src\lib\command\util\virtualdevices.ts
smartthings_platform_sources\smartthings-cli\src\commands\virtualdevices\create-standard.ts
smartthings_platform_sources\smartthings-cli\src\commands\virtualdevices\events.ts
smartthings_platform_sources\smartthings-cli\src\commands\devices\commands.ts
smartthings_platform_sources\smartthings-core-sdk\src\endpoint\virtualdevices.ts
smartthings_platform_sources\SmartThingsEdgeDrivers\drivers\SmartThings\matter-appliance\profiles\refrigerator-freezer.yml
smartthings_platform_sources\SmartThingsEdgeDrivers\drivers\SmartThings\matter-appliance\src\test\test_refrigerator.lua
smartthings_platform_sources\ioter\README.md
smartthings_platform_sources\st-device-sdk-c-ref\apps\capability_sample
smartthings_platform_sources\st-schema-connectors\README.md
ha_core_official\core\homeassistant\components\smartthings\manifest.json
ha_core_official\core\homeassistant\components\smartthings\__init__.py
ha_core_official\core\homeassistant\components\smartthings\number.py
ha_core_official\core\homeassistant\components\smartthings\sensor.py
ha_core_official\core\homeassistant\components\smartthings\binary_sensor.py
deploy\03_沙盒全链路部署.md
simuhome_mqtt_publisher\README.md
```
