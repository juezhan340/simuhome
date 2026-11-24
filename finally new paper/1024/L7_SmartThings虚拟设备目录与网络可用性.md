# L7：SmartThings 虚拟设备目录与网络可用性

最后修改：2026-11-22 22:46（Asia/Shanghai）

本文只回答四个问题：代理打开后是否稳定、能建多少类设备、能建多少种设备、能否对应到具体品牌。

## 1 代理打开后的连接表现

代理打开后，CLI 连续读取设备列表 8 次：

```text
最低      2278 ms
平均      2506 ms
最高      2993 ms
序列      2993, 2962, 2278, 2608, 2287, 2307, 2304, 2306 ms
```

同时做了端到端 Cloud Push 测试：

```text
CLI 将冰箱制冰机 switch 改为 off
→ HA 收到 off

CLI 再改为 on
→ HA 再次收到 on
```

当前判断：

```text
代理开启
├─ CLI API 请求稳定
├─ 设备状态能够持续推送到 HA
└─ 适合继续做实验

代理关闭
├─ 网络仍能连通
├─ 但首次或冷启动请求常达到 30–45 秒
└─ HA 重启、Token 刷新、订阅重连风险较高
```

因此当前应保持代理开启。HA 容器目前没有继承 Windows 宿主代理；已经建立的 Cloud Push 可以继续工作，但长期实验最好给 HA 容器单独配置 `HTTP_PROXY`、`HTTPS_PROXY` 和 `NO_PROXY`。

## 2 大概有多少类设备

SmartThings 的公开资料同时包含“设备类别、Profile 和具体型号指纹”，这三个数字不能混为一谈。

| 统计对象 | 数量 | 含义 |
|---|---:|---|
| CLI 标准虚拟设备原型 | 17 种 | 可以直接创建的快捷设备类型 |
| SmartThings 标准 Capability | 338 种 | 可以用来组合自定义设备能力 |
| 公开 Edge Device Profile | 913 个 | 可研究的 Profile 文件，不是全部已验证 |
| Profile 设备类别 | 63 类 | 冰箱、空调、洗衣机、灯、门锁等大类 |
| Fingerprint 文件 | 60 个 | 已公开的厂商设备识别规则 |
| Fingerprint 条目 | 2546 条 | Zigbee、Z-Wave、Matter 等设备指纹 |
| 唯一设备标签 | 1451 个 | 已标注的具体设备名称或型号变体 |
| Matter Vendor ID | 78 个 | Matter 厂商编号，不含全部 Zigbee/Z-Wave 厂商 |

结论是：设备大类约 63 类，常见家电与传感器类型基本都能找到；可直接创建的固定原型是 17 种；通过自定义 Profile 可以扩展成几百种不同能力组合。

与家电实验最相关的类别包括：

```text
AirPurifier         54 个 Profile
SmartLock           44
KitchenHood         32
LeakSensor          29
SmartPlug           26
HeatPump            17
Refrigerator        12
Fan                 10
AirConditioner       9
BathroomHeater       8
ElectricVehicleCharger 6
RobotCleaner         4
Dishwasher           4
Dryer                4
Washer               4
```

## 3 标准原型与自定义设备有什么区别

17 种标准原型适合快速创建：

```text
Switch / Dimmer Switch / Button / Camera / Color Bulb
Contact Sensor / Dimmer / Garage Door Opener / Lock
Metered Switch / Motion Sensor / Multi-Sensor
Presence Sensor / Refrigerator / RGBW Bulb / Siren / Thermostat
```

自定义 Profile 则允许把 Component 和 Capability 自由组合。例如当前实验已经创建：

```text
冰箱     标准 VIRTUAL_REFRIGERATOR
空调     公开 room-air-conditioner Profile
洗衣机   公开 laundry-washer Profile
烘干机   公开 laundry-dryer Profile
洗碗机   公开 dishwasher Profile
```

5 台设备目前在 HA 中形成 28 个 Entity。自定义 Profile 必须依次执行：

```text
deviceprofiles:create
→ deviceprofiles:publish
→ virtualdevices:create
→ 初始化 Attribute
→ 重启 HA
```

未发布的 `DEVELOPMENT` Profile 不适合作为第三方 OAuth 集成稳定可见的设备来源。

## 4 能否对应到具体品牌

可以，但只对公开了指纹规则的设备成立。

SmartThings 通过 Fingerprint 把厂商与型号映射到 Device Profile：

```text
Zigbee / Z-Wave
  manufacturerName + model
        ↓
Device Profile

Matter
  Vendor ID + Product ID
        ↓
Device Profile
```

公开仓库里已经有这些品牌的指纹示例：

```text
Aqara
eufy
Kwikset
Level
Nuki
ULTRALOQ
Yale
Dreame
Schlage
Lockly
Eve
Zemismart
IKEA
Fibaro
Aeotec
Tuya
```

品牌映射有两个边界：

```text
有 Fingerprint
├─ 可以识别具体厂商
├─ 可以识别部分型号或 productId
└─ 可以匹配到对应 Profile

只有通用 Profile
├─ 可以创建同类设备
├─ 不能自动证明是某个品牌
└─ 只能作为“品牌兼容能力模型”
```

因此论文中可以写“覆盖约 63 类设备，并验证了公开 Fingerprint 对多家厂商的映射”，不能写“公开支持 1451 个品牌设备型号”。1451 是唯一设备标签数量，78 是 Matter Vendor ID 数量，二者都不能直接当作品牌数。

## 5 选择建议

| 研究目标 | 建议 |
|---|---|
| 快速搭建第二设备生态 | 使用 17 种标准原型 |
| 比较不同家电结构 | 选 Refrigerator、AirConditioner、Washer、Dryer、Dishwasher 等 Profile |
| 覆盖更多设备类别 | 从 63 类中抽样 |
| 对应真实品牌型号 | 必须使用 Fingerprint；虚拟设备不自动带品牌身份 |
| 控制论文规模 | 选 5–8 台代表性设备，不建议遍历 913 个 Profile |

## 6 证据路径

```text
smartthings_platform_sources\smartthings-cli\src\lib\command\util\virtualdevices.ts
smartthings_platform_sources\SmartThingsEdgeDrivers\drivers
smartthings_platform_sources\virtual_appliances\README.md
```
