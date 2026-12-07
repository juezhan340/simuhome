# always_direct_D008_plan1：数据说明

最后修改：2026-11-29 21:50（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](always_direct_D008_plan1.json)

```json
{
  "backend": "local",
  "label": "always_direct_D008_plan1",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nYou are the direct planner of a smart-home assistant. Available devices have only status on/off. Names: living_room_light, bedroom_light, living_room_heater, bedroom_heater, living_room_ac, bedroom_ac, living_room_television, coffee_maker, air_purifier, bedroom_blinds, robot_vacuum, front_door_lock.\non means activated: blinds open, lock locked, vacuum cleaning; off means blinds closed, lock unlocked, vacuum docked. Other devices on/off is normal power.\nInfer only necessary device state changes. Do not change unrelated devices, do not unlock doors without explicit request. Use only listed names and status. No scripts, memory variables, tools or explanations.\nThe action format is a JSON object like {\"living_room_light\":{\"status\":\"on\"}}. Empty action is invalid.\nReturn only the action JSON, without intermediate reasoning."
      },
      {
        "role": "user",
        "content": "设备状态：{\"living_room_light\": {\"status\": \"off\"}, \"bedroom_light\": {\"status\": \"off\"}, \"living_room_heater\": {\"status\": \"off\"}, \"bedroom_heater\": {\"status\": \"off\"}, \"living_room_ac\": {\"status\": \"off\"}, \"bedroom_ac\": {\"status\": \"off\"}, \"living_room_television\": {\"status\": \"off\"}, \"coffee_maker\": {\"status\": \"off\"}, \"air_purifier\": {\"status\": \"off\"}, \"bedroom_blinds\": {\"status\": \"off\"}, \"robot_vacuum\": {\"status\": \"off\"}, \"front_door_lock\": {\"status\": \"off\"}}\n用户指令：把咖啡机打开。"
      }
    ],
    "temperature": 0,
    "max_tokens": 900,
    "stream": false,
    "response_format": {
      "type": "json_object"
    },
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "seed": 42,
    "top_p": 1,
    "top_k": 1
  },
  "time": "2026-11-29 21:49",
  "http_status": 200,
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"coffee_maker\":{\"status\":\"on\"}}"
        }
      }
    ],
    "created": 1795960200,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 9,
      "prompt_tokens": 363,
      "total_tokens": 372,
      "prompt_tokens_details": {
        "cached_tokens": 350
      }
    },
    "id": "chatcmpl-4qnUb84RODBkPUMIeqs1q8AVHaHBf7LY",
    "timings": {
      "cache_n": 350,
      "prompt_n": 13,
      "prompt_ms": 49.578,
      "prompt_per_token_ms": 3.8136923076923077,
      "prompt_per_second": 262.2130783815402,
      "predicted_n": 9,
      "predicted_ms": 103.054,
      "predicted_per_token_ms": 12.88175,
      "predicted_per_second": 77.6292041065849
    }
  },
  "seconds": 0.2749
}
```
