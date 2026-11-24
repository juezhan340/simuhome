# L6：SmartThings 接入 Home Assistant 的三种解耦路径

最后修改：2026-11-22 22:46（Asia/Shanghai）

本文只比较三条可选的 SmartThings 接入路线。现有 C-Home/SimuHome MQTT 实现保持不变，只作为工程方法参照；新路径不共享进程、Broker、Topic、设备状态、场景轨迹或 Dashboard。

![SmartThings 接入 Home Assistant 的三条解耦路径（v2）](L6_图1_SmartThings三路径对比_v2_20261122.svg)

三条路线的设备创建阶段相同：

```text
SmartThings CLI
→ 创建云端虚拟设备
→ SmartThings Cloud 保存设备、Capability、状态和命令
```

CLI 只在创建和调试阶段使用。路线 2 和路线 3 的持续运行由各自的 Bridge 或 HA 自定义集成负责，不依赖 CLI 进程。

## 1 当前实现：官方 Cloud 集成

这是本机已经跑通的第一条路径，也是三种方案里的官方生态基线。

```text
SmartThings CLI
→ 创建 5 台云端虚拟设备
→ SmartThings Cloud
→ HA 官方 smartthings 集成
→ 28 个 HA Entity
→ SmartThings Dashboard
```

当前设备是冰箱、空调、洗衣机、烘干机和洗碗机。冰箱提供目标温度、当前温度、门状态、制冰机和功率能耗；空调提供 `climate`、电源、温度与湿度；洗衣机、烘干机和洗碗机提供电源、门或固件状态。

这条路线的优点是已经实际运行、不需要真实家电，设备语义直接来自 SmartThings。限制是 Entity 映射由官方集成决定，依赖智能家居云账号，新增设备后通常需要重启 HA 才会全量发现。

论文中应把它定位为“商业生态接入基线”，不要把它当成自定义接入方法的贡献。

## 2 备选一：独立 SmartThings MQTT 桥

第二条路线模仿现有 MQTT 工程的职责划分，但启动一套完全独立的 SmartThings 链路。

```text
SmartThings CLI
→ 创建同一类云端虚拟设备
→ SmartThings Cloud
→ smartthings_mqtt_bridge
→ Mosquitto-ST :1884
→ HA MQTT 集成（实例 2）
→ HA Entity
```

隔离边界非常明确：

```text
现有路径                      SmartThings 新路径
SimuHome Publisher     ≠     smartthings_mqtt_bridge
127.0.0.1:1883         ≠     127.0.0.1:1884
simuhome/...           ≠     smartthings/...
SimuHome 状态          ≠     SmartThings 状态
```

新 Bridge 负责读取 SmartThings Device/Capability、发布 MQTT Discovery、接收 HA 命令、调用 SmartThings Command、回读状态并记录 Trace。它的 Entity 粒度、单位、命名和失败处理都由我们控制。

这条路线的开发量中等，适合作为论文中的主要对照实现：同一批 SmartThings 设备，分别经过官方集成和自定义 Bridge，比较 Entity 映射、命令成功率、时延和可验证性。

## 3 备选二：自定义 HA 集成

第三条路线不使用官方 `smartthings` 集成，也不使用 MQTT，而是在 HA 中增加独立的 `smartthings_bridge` 自定义集成。

```text
SmartThings CLI
→ 创建同一类云端虚拟设备
→ SmartThings Cloud
→ custom_components\smartthings_bridge
├─ Config Flow / OAuth
├─ DataUpdateCoordinator
├─ REST + Subscription
├─ Entity 平台
└─ Command + State 回读
→ HA Entity
```

需要实现的 Entity 平台包括 `climate`、`number`、`sensor`、`binary_sensor`、`switch` 和 `update`。路线可以直接控制设备能力约束，并为 Trace 提供最完整的上下文。

它的代价最高，需要维护 OAuth、刷新令牌、订阅重连、Config Entry、Entity 注册和设备状态恢复。论文中可用于论证“自定义 HA 原生集成层”，工作量明显高于前两条路线。

## 4 共同记录，不共同运行

三条路线可以使用同一套 Trace 字段，便于论文横向评价：

```json
{
  "source": "smartthings_cloud",
  "device_id": "1eda52d1-82eb-47a7-8d0a-ace810341589",
  "entity_id": "climate.living_room_simuhome_living_room_air_conditioner",
  "action": "climate.set_temperature",
  "arguments": {"temperature": 24},
  "before": 25,
  "after": 24,
  "verified": true,
  "latency_ms": 1780
}
```

来源标记分别为：

```text
smartthings_cloud    路线 1
smartthings_mqtt     路线 2
smartthings_direct   路线 3
```

可以统一的是记录字段、评价指标、HA 观测面和 MCP 命令接口；设备实例、运行进程、Broker、Topic、状态真值和场景轨迹必须保持独立。

## 5 当前证据

```text
D:\homeassistant\config\dashboards\smartthings-dashboard.yaml
D:\homeassistant\config\configuration.yaml
smartthings_platform_sources\smartthings-cli
smartthings_platform_sources\smartthings-core-sdk
smartthings_platform_sources\virtual_appliances\README.md
ha_core_official\core\homeassistant\components\smartthings
ha_core_official\core\homeassistant\components\mqtt
```
