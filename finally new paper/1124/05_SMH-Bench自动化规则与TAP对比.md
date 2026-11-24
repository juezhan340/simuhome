# 05：SMH-Bench 自动化规则与 TAP 对比

最后修改：2026-11-24 22:50（Asia/Shanghai）

本文只讨论两套和自动化规则直接相关的表示：SMH-Bench TC4 使用固定规则对象，HomeGenii 使用带脚本的增强 TAP。前者接近受约束的结构化生成，后者接近代码生成。

## 1 SMH-Bench 的规则任务与模型成绩

SMH-Bench 中与规则直接相关的是 TC4 `Automated Task Scheduling`，共 150 条任务，分为时间触发、状态触发、时间加状态触发三类，各 50 条。

### 1.1 TC4 各模型正确率

数值是完整规则任务成功率。只有触发器、动作、最终状态和无关设备保持都正确，才算通过。

| 模型 | EIA | DR |
|---|---:|---:|
| Qwen3.5-4B | 21.3% | 24.0% |
| Qwen3.5-9B | 36.0% | 25.3% |
| Qwen3.5-397B | 69.3% | 60.0% |
| DeepSeek-V3.2 | 64.0% | 52.0% |
| MiniMax-M2.7 | 42.0% | 38.7% |
| GLM-5 | 42.7% | 52.0% |
| Qwen3.5-Plus | 42.7% | 50.0% |
| GPT-5.4-Mini | 50.7% | 45.3% |
| GPT-5.4 | 49.3% | 65.3% |
| Gemini-3.1-Flash | 48.7% | 62.7% |
| Gemini-3.1-Pro | 64.0% | 70.7% |
| Claude-Haiku-4.5 | 48.0% | 64.0% |
| Claude-Sonnet-4.6 | 68.7% | 68.7% |

```text
EIA：21.3%～69.3%，13 个结果均值 49.80%
DR ：24.0%～70.7%，13 个结果均值 52.21%
```

EIA 是环境交互模式，模型通过工具创建规则；DR 是直接推理模式，模型直接输出结构化规则。论文没有单列 Cron、设备、Service 或参数槽位的准确率。

### 1.2 模型看到什么，结果如何验证

EIA 模式主要提供三个工具：

```text
query_device
control_device
create_automation
```

规则任务最终通过 `create_automation` 提交：

```json
{
  "conditions": {
    "time_cron": "Quartz Cron 或 null",
    "state_expr": "device('...').属性 > 阈值 或 null"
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

评测同时检查：

```text
触发器
├─ Cron 触发时间正确
└─ 状态表达式与标准条件一致

动作
├─ 目标设备和服务正确
├─ 参数正确
├─ 执行后的设备状态正确
└─ 无关设备没有变化
```

## 2 SMH-Bench 的三个规则例子

### 2.1 时间触发

```text
用户：
每天晚上 10 点关闭客厅灯。
```

模型可以先用 `query_device` 找设备，再提交：

```json
{
  "conditions": {
    "time_cron": "0 0 22 * * ? *",
    "state_expr": null
  },
  "actions": [
    {
      "did": "1001",
      "locator": "turn_off",
      "arguments": {}
    }
  ]
}
```

`0 0 22 * * ? *` 表示每天 22:00:00。规则表达高度固定，没有脚本、变量或循环。

### 2.2 状态触发

```text
用户：
厨房连续 15 分钟没有移动时，
关闭玄关风扇灯，并把客厅智能屏音量调到 30。
```

```json
{
  "conditions": {
    "time_cron": null,
    "state_expr": "device('5267').no_move_duration > 900"
  },
  "actions": [
    {
      "did": "1870",
      "locator": "turn_off",
      "arguments": {}
    },
    {
      "did": "7813",
      "locator": "set_volume",
      "arguments": {"volume": 30}
    }
  ]
}
```

模型需要把“15 分钟”转换为 900 秒，并把每台设备显式写成独立 action。

### 2.3 时间加状态

```text
用户：
每天下午 2 点，如果厨房温度仍高于 35°C，
启动客厅扫地机，并把卧室风扇调到高档。
```

```json
{
  "conditions": {
    "time_cron": "0 0 14 * * ? *",
    "state_expr": "device('8666').current_temperature > 35.0"
  },
  "actions": [
    {
      "did": "3607",
      "locator": "start_cleaning",
      "arguments": {}
    },
    {
      "did": "2194",
      "locator": "set_fan_speed",
      "arguments": {"speed": "high"}
    }
  ]
}
```

这里需要同时满足：

```text
每天 14:00
AND 厨房温度严格大于 35°C
AND 启动客厅扫地机
AND 卧室风扇设为 high
AND 无关设备保持原状态
```

只写时间条件、只写温度条件，或者只完成两个动作中的一个，整条任务仍会失败。

## 3 从 TAP 到 HomeGenii 的增强规则

### 3.1 TAP 是什么

TAP 是 `Trigger-Action Programming`：

```text
IF 触发器
THEN 动作
```

例如：

```text
IF 检测到有人
THEN 打开灯
```

普通 TAP 只有触发器和动作。HomeGenii 研究的是增强 TAP：在两者之间加入脚本，用于条件判断、变量、计算、循环和外部 API。

![SMH-Bench 与 HomeGenii 的规则建模对比](05_图1_SMH-Bench与HomeGenii规则建模对比_v1_20261124_2250.svg)

### 3.2 HomeGenii 怎样生成规则

```text
用户自然语言
→ 检索相似的专家增强 TAP
→ 检索设备能力、传感器和 API 上下文
→ 压缩检索结果
→ LLM 生成目标平台代码
→ Schema 校验与自动纠错
→ 沙箱单元测试
→ 用户确认
```

模型看到的不是 `create_automation` 这种固定工具，而是由检索规则和环境上下文组成的 Prompt。输出也不是固定 JSON，而是目标平台可执行的 YAML、JavaScript 或 Python。

### 3.3 TAP 例子

用户：

```text
晚上 11 点关闭所有非必要电器，
同时保持夜灯和安防设备开启。
```

HomeGenii 生成：

```yaml
- trigger:
    platform: time
    at: "23:00:00"

- action:
    - service: python_script
```

脚本部分：

```python
entities_to_turn_off = [
    "ph_hue_white",
    "yeelight_1s",
    "kasa_bulb",
    "keurig_k_elite_coffee_maker",
]

entities_to_keep = [
    "wyze_camera",
    "wemo_sensor",
    "ring_camera",
    "smartthings_door_sensor",
]

for entity_id in entities_to_turn_off:
    hass.turn_off(entity_id)

for entity_id in entities_to_keep:
    hass.turn_on(entity_id)
```

这段增强 TAP 不是简单填写几个槽位。它包含：

```text
时间触发器
设备集合划分
变量赋值
for 循环
批量服务调用
外部设备能力与状态
```

SMH-Bench 无法用单条固定规则表达这种动态集合和循环，只能把需要控制的设备逐一展开成 actions。

### 3.4 HomeGenii 的规则准确率

HomeGenii 的准确率指：生成代码能够解析、符合 schema、通过全部单元测试，并在沙箱中端到端执行。

| 生成模型 | 家庭 1 | 家庭 2 | 家庭 3 | 家庭 4 |
|---|---:|---:|---:|---:|
| ChatGPT-5 | 81.19% | 80.59% | 78.22% | 79.80% |
| Gemini-2.5 Pro | 84.75% | 84.36% | 82.18% | 83.37% |
| DeepSeek-R1 | 80.20% | 78.22% | 77.23% | 80.20% |

论文摘要概括为约 `84%`，对应最好的模型和家庭配置。无 RAG 基线约为 `14%～15%`，CoT 约为 `18%～25%`，Sasha 约为 `18%～24%`，ChatIoT 约为 `37%～53%`。

### 3.5 两种规则表示的关键区别

```text
SMH-Bench TC4
├─ 固定规则 schema
├─ 模型通过 create_automation 提交
├─ 表达 Cron、状态表达式和 Service 调用
├─ 不能写循环、变量、函数或外部 API
└─ 验证触发器和最终环境状态

HomeGenii
├─ 增强 TAP
├─ RAG 检索专家规则与家庭上下文
├─ LLM 生成目标平台代码
├─ 可以写变量、循环、条件、计算和 API
└─ 验证 Schema、单元测试和沙箱执行
```

两者的准确率不能直接横比。SMH-Bench 考察固定规则表达下的完整任务成功率；HomeGenii 考察开放代码表达下的测试通过率。

HomeGenii 代码与数据公开于 `https://github.com/universeMorn/HomeGenii`。SMH-Bench 论文仍标注 `Data and Code: Coming soon.`，当前没有公开实现可直接运行。
