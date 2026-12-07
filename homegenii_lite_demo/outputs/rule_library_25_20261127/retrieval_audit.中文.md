# 25条库覆盖与实际检索检查

最后修改：2026-11-27 23:14（Asia/Shanghai）

同名JSON保存本次25条库覆盖与实际检索检查。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "time": "2026-11-27 23:14",
  "library_count": 25,
  "simulated_entities": 27,
  "taxonomy_counts": {
    "health": 6,
    "efficiency": 7,
    "safety": 6,
    "personalization": 6
  },
  "pattern_counts": {
    "conditional_loop": 5,
    "aggregation": 5,
    "event_sequence": 5,
    "poll_timeout": 5,
    "state_machine": 5
  },
  "native_query": "每天23点关闭客厅电视和主灯，开启侧灯；读取客厅PM10，超过阈值则开净化器，否则关净化器。默认阈值75；也允许专用演示事件传入不同阈值，以便立即验收两个分支。",
  "native_retrieval": {
    "library_size": 25,
    "cluster_count": 4,
    "selected_clusters": [
      1,
      0,
      3
    ],
    "probabilities": {
      "0": 0.30135,
      "1": 0.43086,
      "2": 0.09435,
      "3": 0.17345
    },
    "rules": [
      {
        "id": "air",
        "cluster": 1,
        "score": 0.12665
      },
      {
        "id": "poll",
        "cluster": 1,
        "score": 0.07702
      }
    ]
  },
  "self_query_checks": [
    {
      "case": "air",
      "query": "客厅PM10进入大于75的区间且净化器关闭时开启它。",
      "retrieved": [
        "air",
        "poll"
      ],
      "self_in_top2": true
    },
    {
      "case": "night",
      "query": "每天晚上23点关闭所有非必要设备，但保持夜灯和安防设备开启。",
      "retrieved": [
        "night",
        "smoke_shutdown"
      ],
      "self_in_top2": true
    },
    {
      "case": "average",
      "query": "每天20点计算卧室和书房平均温度，大于28度打开卧室风扇，否则关闭。",
      "retrieved": [
        "average",
        "duration"
      ],
      "self_in_top2": true
    },
    {
      "case": "sequence",
      "query": "开门后120秒内若检测到运动就提醒，超过两分钟则不提醒。",
      "retrieved": [
        "sequence",
        "duration"
      ],
      "self_in_top2": true
    },
    {
      "case": "duration",
      "query": "门持续打开120秒后提醒我，中途关闭则取消提醒。",
      "retrieved": [
        "duration",
        "sequence"
      ],
      "self_in_top2": true
    },
    {
      "case": "weather",
      "query": "每天早上6点查询天气，雨天关闭花园浇水，没雨则开启浇水。",
      "retrieved": [
        "weather",
        "leak_protection"
      ],
      "self_in_top2": true
    },
    {
      "case": "away",
      "query": "家庭模式切换到离家时记录away状态，并关闭非必要设备。",
      "retrieved": [
        "away",
        "night"
      ],
      "self_in_top2": true
    },
    {
      "case": "poll",
      "query": "每60秒检查PM10，超过150时发送提醒。",
      "retrieved": [
        "poll",
        "air"
      ],
      "self_in_top2": true
    },
    {
      "case": "return_home",
      "query": "家庭模式从离家切回居家时，记录居家并开启欢迎灯。",
      "retrieved": [
        "return_home",
        "away"
      ],
      "self_in_top2": true
    },
    {
      "case": "sleep_mode",
      "query": "进入睡眠模式时记录sleep，关闭电视与咖啡机，开启夜灯。",
      "retrieved": [
        "sleep_mode",
        "coffee_after_return"
      ],
      "self_in_top2": true
    },
    {
      "case": "vacation_mode",
      "query": "进入度假模式记录vacation，关电暖器，按天气决定浇水。",
      "retrieved": [
        "vacation_mode",
        "weather"
      ],
      "self_in_top2": true
    },
    {
      "case": "guest_mode",
      "query": "进入访客模式记录guest，开启玄关灯并按我的选择关闭摄像头。",
      "retrieved": [
        "guest_mode",
        "return_home"
      ],
      "self_in_top2": true
    },
    {
      "case": "vacancy_delay",
      "query": "连续五分钟没有运动才关闭电视与夜灯，中途有运动则取消。",
      "retrieved": [
        "vacancy_delay",
        "double_motion"
      ],
      "self_in_top2": true
    },
    {
      "case": "humidity_duration",
      "query": "湿度超过65持续两分钟才开除湿机，中途回落则取消。",
      "retrieved": [
        "humidity_duration",
        "duration"
      ],
      "self_in_top2": true
    },
    {
      "case": "air_reminder",
      "query": "每分钟检查PM10，超过150时提醒，但十分钟内不要重复提醒。",
      "retrieved": [
        "poll",
        "duration"
      ],
      "self_in_top2": false
    },
    {
      "case": "double_motion",
      "query": "20秒内两次运动上升沿开玄关灯，触发后这对事件不再复用。",
      "retrieved": [
        "double_motion",
        "duration"
      ],
      "self_in_top2": true
    },
    {
      "case": "door_night_light",
      "query": "晚上22点到早上6点，开门后90秒内检测到运动才开玄关灯。",
      "retrieved": [
        "sequence",
        "departure_sequence"
      ],
      "self_in_top2": false
    },
    {
      "case": "departure_sequence",
      "query": "运动结束后60秒内关门时，提醒我核对离家设备，不直接认定离家。",
      "retrieved": [
        "departure_sequence",
        "away"
      ],
      "self_in_top2": true
    },
    {
      "case": "coffee_after_return",
      "query": "先报告到家，180秒内再出现运动且处于居家模式才开咖啡机，每次到家只用一次。",
      "retrieved": [
        "coffee_after_return",
        "return_home"
      ],
      "self_in_top2": true
    },
    {
      "case": "max_temperature",
      "query": "14点比较卧室与书房最高温，大于30度开风扇，否则关闭。",
      "retrieved": [
        "max_temperature",
        "vacancy_delay"
      ],
      "self_in_top2": true
    },
    {
      "case": "temperature_difference",
      "query": "18点室内两室平均温比室外高至少3度，且室外至少18度，才开风扇。",
      "retrieved": [
        "average",
        "temperature_difference"
      ],
      "self_in_top2": true
    },
    {
      "case": "presence_vote",
      "query": "每30秒查看三个运动传感器，至少两个报告运动时提醒一次，持续满足不重复。",
      "retrieved": [
        "duration",
        "vacancy_delay"
      ],
      "self_in_top2": false
    },
    {
      "case": "power_budget",
      "query": "每分钟汇总电视与咖啡机功率，超过1000瓦只关闭咖啡机，保留电视。",
      "retrieved": [
        "power_budget",
        "coffee_after_return"
      ],
      "self_in_top2": true
    },
    {
      "case": "smoke_shutdown",
      "query": "模拟烟雾出现时关闭非必要设备并提醒，保留夜灯和安防。",
      "retrieved": [
        "night",
        "smoke_shutdown"
      ],
      "self_in_top2": true
    },
    {
      "case": "leak_protection",
      "query": "模拟漏水出现时关闭所有开启的指定水阀，然后提醒。",
      "retrieved": [
        "leak_protection",
        "smoke_shutdown"
      ],
      "self_in_top2": true
    }
  ],
  "self_in_top2": 22,
  "warning": "库内同义查询检索检查，不是独立泛化评测；参考库25条不表示25条都已部署到HA。"
}
```
