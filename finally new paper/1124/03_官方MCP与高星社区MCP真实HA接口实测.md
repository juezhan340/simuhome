# 03：官方 MCP 与高星社区 MCP 真实 HA 接口实测

最后修改：2026-11-24 21:08（Asia/Shanghai）

本文把两套 MCP 分别接到当前运行中的 Home Assistant，只观察 `tools/list`、prompts、resources 和只读查询结果。测试期间没有控制设备，也没有修改 HA 配置。官方 MCP 使用当前 HA 已启用的 `mcp_server` 集成；社区 MCP 使用刚下载到本地的 `homeassistant-ai/ha-mcp` 源码，以 stdio 方式连接同一个 HA。

```text
同一套真实 HA
├─ 官方 mcp_server
│  └─ Streamable HTTP：http://127.0.0.1:8123/api/mcp
│
└─ homeassistant-ai/ha-mcp 9.2.0
   └─ 本地源码 + stdio
      └─ D:\D_coderesource\simuhome\mcp_external_sources\homeassistant-ai-ha-mcp

共同后端
└─ HA 2026.6.4
   ├─ SmartThings
   ├─ Xiaomi Home
   ├─ MQTT/SimuHome
   └─ 其他内置集成
```

## 1 接入范围与环境

| 项目 | 实测结果 |
|---|---|
| HA 运行版本 | `2026.6.4` |
| 家庭名称 | 我的家 |
| State Machine 中 Entity 数 | 86 |
| Service Registry 中 Service 数 | 244 |
| Area 数 | 5 |
| SmartThings | 5 台 Device，28 条 Entity |
| Xiaomi Home | 1 台 Device，12 条 Entity |
| MQTT / SimuHome | 16 台 Device，25 条 Entity |
| hOn | 当前没有配置项，未接入 |

SmartThings 当前设备：

```text
SimuHome Kitchen Refrigerator          16 条 Entity
SimuHome Dishwasher                     3 条 Entity
SimuHome Laundry Washer                 2 条 Entity
SimuHome Laundry Dryer                  2 条 Entity
SimuHome Living Room Air Conditioner    5 条 Entity
```

小米当前设备：

```text
米家对开门冰箱（适用610L/606L/616L）
manufacturer = 6小米大家电-对接奥玛
model        = midjd6.fridge.6101
Entity       = 12 条
```

本机原来的 HA Token 已失效，本次通过 HA 现有登录会话生成了新的长期令牌，只保存在本地 `_secrets\ha_token.txt`，没有写入文档或源码。

## 2 官方 MCP 暴露了什么

官方 MCP 直接使用当前 HA 中的 `mcp_server` 配置项。实测端点：

```text
http://127.0.0.1:8123/api/mcp
```

当前暴露 12 个 Tool、1 个 Prompt、1 个 Resource：

| Tool | 主要参数 | 用途 |
|---|---|---|
| `HassTurnOn` | `name`, `area`, `floor`, `domain`, `device_class` | 打开、锁住或按下设备 |
| `HassTurnOff` | `name`, `area`, `floor`, `domain`, `device_class` | 关闭、解锁或释放设备 |
| `HassClimateSetTemperature` | `temperature`, `area`, `name`, `floor` | 设置温控目标温度 |
| `HassFanSetSpeed` | `name`, `area`, `floor`, `percentage` | 设置风扇百分比 |
| `HassCancelAllTimers` | `area` | 取消计时器 |
| `HassBroadcast` | `message` | 家庭广播 |
| `HassListAddItem` | `item`, `name` | 添加待办 |
| `HassListCompleteItem` | `item`, `name` | 完成待办 |
| `HassListRemoveItem` | `item`, `name` | 删除待办 |
| `todo_get_items` | `todo_list`, `status` | 查询待办 |
| `GetDateTime` | 无 | 查询日期时间 |
| `GetLiveContext` | `name`, `domain`, `area` | 查询当前设备状态 |

```text
Prompt
└─ Assist

Resource
└─ homeassistant://assist/context-snapshot
```

官方接口是“意图型”工具面。模型用设备名、Area、Floor 和 Domain 表达目标，由 HA Assist LLM API 完成目标解析与动作选择。它不直接暴露 Entity Registry、Config Entry、自动化 CRUD 或文件系统，普通家庭控制所需的动作面较小。

对当前 HA 调用 `GetLiveContext(domain=[sensor, number, binary_sensor, climate])`，返回了 SmartThings 和小米设备的实时状态，例如：

```text
SmartThings
├─ climate：Air Conditioner
├─ binary_sensor：冰箱门、冷冻室门、洗碗机门
├─ sensor：冰箱温度、冷冻室温度、制冷设定点
└─ number：冰箱目标温度、冷冻室目标温度

Xiaomi Home
├─ sensor：米家冰箱冷藏室温度 2°C
├─ sensor：米家冰箱冷冻室温度 -20°C
└─ sensor：室内环境温度 25°C
```

官方 MCP 在当前 HA 中可用，但其数据面来自 HA Entity/State/Service，不包含 SmartThings 的 Component、Capability、Attribute、Command 原始树。

## 3 高星社区 MCP 暴露了什么

本地源码版本与提交：

```text
仓库     homeassistant-ai/ha-mcp
路径     D:\D_coderesource\simuhome\mcp_external_sources\homeassistant-ai-ha-mcp
版本     9.2.0
commit   7b50b56139f42c8813f26d555c88e84efd0fa7b2
运行     uv + Python 3.14 + stdio
```

实测 MCP 能力面：

```text
Tools      77
Prompts    0
Resources  17
```

17 个 Resource 都属于 `home-assistant-best-practices` skill：

```text
skill://home-assistant-best-practices/SKILL.md
skill://home-assistant-best-practices/references/automation-actions.md
skill://home-assistant-best-practices/references/device-control.md
skill://home-assistant-best-practices/references/domain-docs.md
skill://home-assistant-best-practices/references/examples.yaml
skill://home-assistant-best-practices/references/triggers-and-conditions.md
...
```

77 个 Tool 中，与设备状态和控制直接相关的主要接口如下：

| 类别 | 代表 Tool | 接口方式 |
|---|---|---|
| 全局概览 | `ha_get_overview` | 返回 Entity、Domain、Service、Area 统计和状态摘要 |
| 设备与 Entity 查询 | `ha_search`, `ha_get_state`, `ha_get_device`, `ha_get_entity` | 直接使用 `entity_id`、Domain、Area 或模糊名称 |
| Service 查询与调用 | `ha_list_services`, `ha_call_service` | 读取全局 Service Registry，按 domain/service/entity_id 调用 |
| 批量控制 | `ha_bulk_control` | 对多个 Entity 执行确定性批量操作 |
| 操作确认 | `ha_get_operation_status` | 通过 WebSocket 查询批量操作结果 |
| 历史与日志 | `ha_get_history`, `ha_get_logs`, `ha_get_automation_traces` | 读取 Recorder、系统日志和自动化 trace |
| 配置管理 | `ha_config_get_*`, `ha_config_set_*`, `ha_config_remove_*` | 管理自动化、脚本、场景、Helper、Dashboard、日历等 |
| 系统管理 | `ha_manage_*`, `ha_restart`, `ha_reload_core` | HACS、备份、更新、App、日志、主题和重启 |
| 辅助能力 | `ha_eval_template`, `ha_get_system_health`, `ha_report_issue` | 模板执行、系统健康、诊断报告 |

实际调用 `ha_get_overview(detail_level="minimal")` 得到：

```text
total_entities = 86
total_domains  = 17
total_services = 244
total_areas    = 5

主要 Entity Domain
├─ sensor        41
├─ switch        12
├─ binary_sensor  7
├─ update         6
├─ number         4
├─ climate        3
└─ 其他          13
```

实际调用 `ha_search(query="冰箱")` 返回 15 条 Entity：

```text
SmartThings
├─ binary_sensor...refrigerator_fridge_door
├─ number...refrigerator_fridge_temperature
└─ sensor...refrigerator_fridge_temperature

Xiaomi Home
├─ sensor...temperature_p_3_1       冷藏室温度
├─ sensor...temperature_p_4_1       冷冻室温度
├─ number...target_temperature_p_3_2
├─ number...target_temperature_p_4_2
├─ select...mode_p_2_2
├─ 故障、门未关、压缩机、环境温度等传感器
└─ reset button / fault event
```

这证明高星 MCP 能直接覆盖当前 SmartThings 与 Xiaomi Home 设备，但它使用的是 HA Entity、State、Device Registry 和 Service Registry，SmartThings 原始 Component/Capability 同样不会直接出现在 MCP Tool 参数中。

## 4 两套 MCP 的接口差异

| 维度 | 官方 MCP | homeassistant-ai/ha-mcp |
|---|---|---|
| Tool 数 | 12 | 77 |
| Prompt | 1 个 Assist Prompt | 0 |
| Resource | 1 个实时上下文快照 | 17 个 HA 最佳实践 Resource |
| 核心抽象 | Assist intent + Device/Area 名称 | HA Entity/State/Service + Registry/Config |
| 状态查询 | `GetLiveContext` | `ha_get_state`, `ha_search`, `ha_get_overview` |
| 控制方式 | 预定义家庭意图工具 | 通用 `ha_call_service` + 批量控制 |
| 设备标识 | 名称、Area、Domain 为主 | `entity_id`、Domain、Service 精确寻址 |
| 管理能力 | 家庭控制为主 | 自动化、脚本、Helper、Dashboard、HACS、备份、系统管理 |
| 上下文压力 | 小 | 大，完整工具 schema 明显更重 |
| 当前 HA 兼容 | 容器内现有官方集成直接可用 | 本地源码以 standalone stdio 成功连接 HA 2026.6.4 |
| 适合的研究用途 | 对齐真实语音助手接口基线 | 快速遍历和剖析 HA 全量运行接口 |

两套 MCP 处理设备控制的路径可以统一画成：

```text
SmartThings / Xiaomi Home 原始语义
│
▼
HA 插件转换为 Entity
│
▼
Entity Registry + State Machine + Service Registry
│
├─ 官方 MCP
│  └─ Assist intent → HA API
│
└─ homeassistant-ai/ha-mcp
   └─ Entity/State/Service Tool → HA API
```

差异主要发生在 HA 统一层之上：官方 MCP 提供更小、更偏家庭任务的意图接口；高星 MCP 提供更大、更接近 HA 原生 API 的管理接口。两者都没有绕开 HA 直接读取 SmartThings 的 Capability 树。

## 5 对当前研究的直接结论

官方 MCP 适合作为“真实助手接口”基线，工具少、调用语义集中，但无法覆盖完整设备功能面和 HA 配置面。高星 MCP 适合做接口普查和 HA 运行面验证，能在同一套 Tool 下访问 SmartThings、小米与 MQTT 设备，但 77 个 Tool 对端侧小模型形成明显的 schema 和决策负担。

当前设备已经足够证明两件事：SmartThings 与 Xiaomi Home 的差异会在插件层被转换成不同的 Entity 集合；进入 HA 后，两套 MCP 都只通过统一的 Entity、State 和 Service 接口进行操作。后续 Capability/MCP 适配层应当继续建立在 HA 统一运行面之上，同时保留来源插件、Device、Entity 和 Service 的绑定关系。

## 6 本地证据位置

```text
官方 MCP 源码（HA 2026.7.0.dev0）
ha_core_official\core\homeassistant\components\mcp_server

官方 MCP 客户端源码
ha_core_official\core\homeassistant\components\mcp

高星社区 MCP 源码
mcp_external_sources\homeassistant-ai-ha-mcp

MCP 通用探针
_tools\mcp_probe.py

本机 HA 长期令牌，不提交
_secrets\ha_token.txt
```
