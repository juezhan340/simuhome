# 01：SmartThings 虚拟设备功能面梳理

最后修改：2026-11-24 15:35（Asia/Shanghai）

本文统计当前 SmartThings 账号中已经创建的虚拟设备，重点观察 SmartThings 如何通过 Component 与 Capability 组合设备功能面。当前统计来自 SmartThings API，不依赖 HA 页面是否已经刷新或显示这些设备。

## 1 注册范围与总量

当前共注册 31 台虚拟设备：

```text
标准原型设备        18 台
公开 Edge Profile   13 台
```

其中已经包括此前创建的 5 台家电，以及为覆盖能力面补充的开关、灯、传感器、门锁、窗帘、热水器、媒体设备等类型。

总体结构统计：

| 项目 | 数量 |
|---|---:|
| Device | 31 |
| Component 实例 | 44 |
| 不同 Component 名称 | 9 |
| Capability 引用次数 | 191 |
| 不同 Capability | 67 |
| SmartThings 标准定义的 Capability | 65 |
| `synthetic.*` Capability | 2 |
| Attribute 引用次数 | 124 |
| 不同 Attribute 名称 | 114 |
| Command 引用次数 | 105 |
| 不同 Command 名称 | 72 |
| 可发送 Command 的 Capability | 43 |
| 不同设备能力组合 | 30 |

31 台设备产生 30 种不同能力组合，是因为两台冰箱使用了相同的冰箱 Profile。

## 2 功能面的层级

SmartThings 的设备功能面由四层组成：

```text
Device
└─ Component
   └─ Capability
      ├─ Attribute
      └─ Command
```

同一个 Device 可以包含多个 Component：

```text
冰箱
├─ main
├─ freezer
├─ cooler
├─ cvroom
├─ icemaker
└─ icemaker-02

空气净化器
├─ main
├─ hepaFilter
└─ activatedCarbonFilter

媒体设备
├─ main
└─ speaker
```

同一个 Capability 也可以出现在不同设备或不同 Component 中。例如：

```text
switch
├─ 普通开关
├─ 制冰机
├─ 灯泡
├─ 媒体设备
└─ 烤箱/灶具

thermostatCoolingSetpoint
├─ 空调
├─ 冰箱冷藏室
└─ 冰箱冷冻室
```

因此，一个 Capability 并不等价于一种设备；设备类型由 Component 和 Capability 的组合决定。

## 3 设备与 Component / Capability 清单

| 设备 | Component | Capability |
|---|---|---|
| SimuHome Dishwasher | `main` | `contactSensor`、`firmwareUpdate`、`mode`、`operationalState`、`refresh`、`switch`、`temperatureAlarm`、`waterFlowAlarm` |
| SimuHome Kitchen Refrigerator | `main` | `contactSensor`、`demandResponseLoadControl`、`powerConsumptionReport`、`refresh`、`refrigeration`、`temperatureMeasurement`、`thermostatCoolingSetpoint` |
|  | `freezer` | `contactSensor`、`temperatureMeasurement`、`thermostatCoolingSetpoint` |
|  | `cooler` | `contactSensor`、`temperatureMeasurement`、`thermostatCoolingSetpoint` |
|  | `cvroom` | `contactSensor` |
|  | `icemaker` | `switch` |
|  | `icemaker-02` | `switch` |
| SimuHome Laundry Dryer | `main` | `firmwareUpdate`、`mode`、`operationalState`、`refresh`、`switch` |
| SimuHome Laundry Washer | `main` | `firmwareUpdate`、`laundryWasherRinseMode`、`laundryWasherSpinSpeed`、`mode`、`operationalState`、`refresh`、`switch` |
| SimuHome Living Room Air Conditioner | `main` | `airConditionerFanMode`、`fanSpeedPercent`、`firmwareUpdate`、`refresh`、`relativeHumidityMeasurement`、`switch`、`temperatureMeasurement`、`thermostatCoolingSetpoint`、`thermostatHeatingSetpoint`、`thermostatMode`、`thermostatOperatingState`、`windMode` |
| ST Surface Air Purifier | `main` | `airPurifierFanMode`、`airQualityHealthConcern`、`fanSpeedPercent`、`fineDustSensor`、`firmwareUpdate`、`refresh`、`relativeHumidityMeasurement`、`temperatureMeasurement`、`tvocMeasurement` |
|  | `hepaFilter` | `filterState`、`filterStatus` |
|  | `activatedCarbonFilter` | `filterState`、`filterStatus` |
| ST Surface Button | `main` | `button`、`refresh` |
| ST Surface Camera | `main` | `motionSensor`、`switch`、`videoCapture` |
| ST Surface Color Bulb | `main` | `colorControl`、`firmwareUpdate`、`refresh`、`switch`、`switchLevel`、`synthetic.lightingEffectFade` |
| ST Surface Contact Sensor | `main` | `contactSensor`、`refresh` |
| ST Surface Cooktop | `main` | `firmwareUpdate`、`refresh`、`switch` |
| ST Surface Dimmer | `main` | `refresh`、`switchLevel` |
| ST Surface Dimmer Switch | `main` | `refresh`、`switch`、`switchLevel` |
| ST Surface Fan | `main` | `airConditionerFanMode`、`fanOscillationMode`、`fanSpeedPercent`、`firmwareUpdate`、`refresh`、`windMode` |
| ST Surface Garage Door Opener | `main` | `contactSensor`、`doorControl`、`refresh` |
| ST Surface Lock | `main` | `battery`、`lock`、`refresh` |
| ST Surface Media Device | `main` | `firmwareUpdate`、`keypadInput`、`mediaPlayback`、`mediaTrackControl`、`refresh`、`switch` |
|  | `speaker` | `audioMute`、`audioVolume`、`refresh` |
| ST Surface Metered Switch | `main` | `actuator`、`configuration`、`energyMeter`、`healthCheck`、`light`、`powerMeter`、`refresh`、`sensor`、`switch` |
| ST Surface Microwave | `main` | `cookTime`、`firmwareUpdate`、`mode`、`operationalState`、`refresh` |
| ST Surface Motion Sensor | `main` | `battery`、`motionSensor`、`refresh`、`temperatureMeasurement` |
| ST Surface Multi Sensor | `main` | `accelerationSensor`、`battery`、`contactSensor`、`firmwareUpdate`、`refresh`、`temperatureMeasurement`、`threeAxis` |
| ST Surface Presence Sensor | `main` | `presenceSensor`、`refresh` |
| ST Surface Refrigerator | `main` | `contactSensor`、`demandResponseLoadControl`、`powerConsumptionReport`、`refresh`、`refrigeration`、`temperatureMeasurement`、`thermostatCoolingSetpoint` |
|  | `freezer` | `contactSensor`、`temperatureMeasurement`、`thermostatCoolingSetpoint` |
|  | `cooler` | `contactSensor`、`temperatureMeasurement`、`thermostatCoolingSetpoint` |
|  | `cvroom` | `contactSensor` |
|  | `icemaker` | `switch` |
|  | `icemaker-02` | `switch` |
| ST Surface RGBW Bulb | `main` | `colorControl`、`colorTemperature`、`firmwareUpdate`、`refresh`、`switch`、`switchLevel`、`synthetic.lightingEffectCircadian`、`synthetic.lightingEffectFade` |
| ST Surface Robot Cleaner | `main` | `firmwareUpdate`、`mode`、`refresh`、`robotCleanerOperatingState`、`serviceArea` |
| ST Surface Siren | `main` | `alarm`、`refresh` |
| ST Surface Smart Lock | `main` | `firmwareUpdate`、`lock`、`lockAlarm`、`refresh`、`remoteControlStatus` |
| ST Surface Switch | `main` | `refresh`、`switch` |
| ST Surface Thermostat | `main` | `battery`、`temperatureMeasurement`、`thermostatCoolingSetpoint`、`thermostatFanMode`、`thermostatHeatingSetpoint`、`thermostatMode`、`thermostatOperatingState` |
| ST Surface Water Heater | `main` | `energyMeter`、`firmwareUpdate`、`mode`、`powerConsumptionReport`、`powerMeter`、`refresh`、`temperatureMeasurement`、`thermostatHeatingSetpoint`、`thermostatMode` |
| ST Surface Window Covering | `main` | `firmwareUpdate`、`refresh`、`statelessWindowShadeLevelStep`、`windowShade`、`windowShadeLevel`、`windowShadePreset`、`windowShadeTiltLevel` |

## 4 可执行功能面

65 个标准 Capability 中，有 43 个包含 Command，共出现 105 次 Command 引用，其中不同 Command 名称有 72 个。

主要控制面包括：

```text
电源与亮度
  switch.on / off
  switchLevel.setLevel

颜色
  colorControl.setColor / setHue / setSaturation
  colorTemperature.setColorTemperature

温控
  thermostatMode.off / heat / cool / auto / emergencyHeat / setThermostatMode
  thermostatCoolingSetpoint.setCoolingSetpoint
  thermostatHeatingSetpoint.setHeatingSetpoint
  thermostatFanMode.fanOn / fanAuto / fanCirculate / setThermostatFanMode
  airConditionerFanMode.setFanMode
  airPurifierFanMode.setAirPurifierFanMode

窗户与门
  windowShade.open / close / pause
  windowShadeLevel.setShadeLevel
  windowShadePreset.setPresetPosition
  windowShadeTiltLevel.setShadeTiltLevel
  doorControl.open / close
  lock.lock / unlock / unlatch

媒体
  mediaPlayback.play / pause / stop / rewind / fastForward
  mediaTrackControl.previousTrack / nextTrack
  audioVolume.setVolume / volumeUp / volumeDown
  audioMute.mute / unmute / setMute

家电运行
  operationalState.start / pause / resume / stop
  mode.setMode
  refrigeration.setRapidCooling / setRapidFreezing / setDefrost
  robotCleanerOperatingState.start / pause / goHome
  serviceArea.selectAreas
  cookTime.setCookTime
```

还有一批只读或组合型 Capability：

```text
temperatureMeasurement
relativeHumidityMeasurement
contactSensor
motionSensor
presenceSensor
accelerationSensor
fineDustSensor
tvocMeasurement
battery
powerMeter
energyMeter
filterState
filterStatus
lockAlarm
temperatureAlarm
waterFlowAlarm
```

## 5 SmartThings 的组合能力

本批设备直接验证了 SmartThings 的 Capability 组合模型：

```text
一个设备包含多个 Component
一个 Component 包含多个 Capability
一个 Capability 包含 Attribute 和 Command
同一个 Capability 可以被不同设备复用
```

典型组合：

```text
冰箱
  main + freezer + cooler + cvroom + 2 个 icemaker

空气净化器
  main + 两个滤芯 Component

媒体设备
  main + speaker

温控器
  temperatureMeasurement
  + thermostatMode
  + heatingSetpoint
  + coolingSetpoint
  + fanMode
  + operatingState
```

这说明论文中的统一能力层不能只按 `device_label` 建表。至少需要保留：

```text
Device ID
Component ID
Capability ID
Attribute
Command
```

统一 MCP 功能面时，可以把多 Component 设备拆成子能力：

```text
冰箱
├─ refrigerator.cooler.temperature
├─ refrigerator.freezer.temperature
├─ refrigerator.cooler.door
├─ refrigerator.freezer.door
├─ refrigerator.icemaker_1
└─ refrigerator.icemaker_2
```

## 6 对论文的用途

这一批设备可以作为 SmartThings 功能面的基础语料：

```text
31 台设备
→ 30 种能力组合
→ 67 种 Capability
→ 114 个 Attribute 名称
→ 72 个 Command 名称
```

论文正文不需要逐项列出所有设备，可以只保留总体数量、代表性组合和关键 Capability；完整清单作为附录或工件。

当前数据是 SmartThings API 级功能面。HA SmartThings 集成是否把这些 Capability 全部映射为 Entity，需要另做一次 HA 运行快照。本批次暂不因页面显示问题缩小注册范围。

## 7 复现命令

```powershell
cd D:\D_coderesource\simuhome\smartthings_platform_sources\smartthings-cli

node dist\src\run.js devices --json
node dist\src\run.js capabilities --standard --json
```

单台设备的结构和状态：

```powershell
node dist\src\run.js devices "<device-id>" --json
node dist\src\run.js devices:status "<device-id>" --json
node dist\src\run.js devices:presentation "<device-id>" --json
```
