# 具体脚本的分支验算与HA官方编译检查

最后修改：2026-11-27 22:35（Asia/Shanghai）

同名JSON保存本次具体脚本的分支验算与HA官方编译检查。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "scope": "本地替身分支验算＋HA容器内官方编译器静态检查；未启用集成、未部署脚本、未执行真实设备动作",
  "branch_cases": [
    {
      "pm10_input": "25",
      "calls": [
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_tv"
          }
        },
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_main_light"
          }
        },
        {
          "domain": "switch",
          "service": "turn_on",
          "data": {
            "entity_id": "switch.simuhome_living_room_side_light"
          }
        },
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_purifier"
          }
        }
      ],
      "logs": [],
      "passed": true
    },
    {
      "pm10_input": "100",
      "calls": [
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_tv"
          }
        },
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_main_light"
          }
        },
        {
          "domain": "switch",
          "service": "turn_on",
          "data": {
            "entity_id": "switch.simuhome_living_room_side_light"
          }
        },
        {
          "domain": "switch",
          "service": "turn_on",
          "data": {
            "entity_id": "switch.simuhome_living_room_purifier"
          }
        }
      ],
      "logs": [],
      "passed": true
    },
    {
      "pm10_input": null,
      "calls": [
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_tv"
          }
        },
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_main_light"
          }
        },
        {
          "domain": "switch",
          "service": "turn_on",
          "data": {
            "entity_id": "switch.simuhome_living_room_side_light"
          }
        }
      ],
      "logs": [
        "没有有效的客厅PM10读数，本轮不调整净化器"
      ],
      "passed": true
    },
    {
      "pm10_input": "unavailable",
      "calls": [
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_tv"
          }
        },
        {
          "domain": "switch",
          "service": "turn_off",
          "data": {
            "entity_id": "switch.simuhome_living_room_main_light"
          }
        },
        {
          "domain": "switch",
          "service": "turn_on",
          "data": {
            "entity_id": "switch.simuhome_living_room_side_light"
          }
        }
      ],
      "logs": [
        "没有有效的客厅PM10读数，本轮不调整净化器"
      ],
      "passed": true
    }
  ],
  "ha_restricted_python_compile": {
    "errors": [],
    "warnings": []
  }
}
```
