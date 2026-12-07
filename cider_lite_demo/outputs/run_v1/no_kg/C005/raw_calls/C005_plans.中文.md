最后修改：2026-12-04 17:09（Asia/Shanghai）

真实模型调用；离线DeepSeek与在线本地Qwen分开记录，不含认证头或凭据。

```json
{
  "time": "2026-12-04 17:09",
  "provider": "local_qwen4b",
  "request": {
    "model": "cider-qwen3-4b-q4_k_m",
    "messages": [
      {
        "role": "system",
        "content": "Do not repeat conclusions. No emoji or status reports. Return only the requested JSON. 不重复结论，不输出汇报、寒暄或emoji。\n你是本地家庭设备规划器。输入包含用户需求、当前设备状态、能力及可选知识图谱证据。严格只输出JSON {\"plans\":[{\"actions\":[...]}]}。\n每个动作仅为 {\"device\":\"完整设备ID\",\"op\":\"set\",\"field\":\"字段\",\"value\":合法值} 或 {\"device\":\"完整设备ID\",\"op\":\"get\",\"field\":\"字段\"}。\n查询只能get且不得set。设置参数仅修改列出的字段，不自动开机。布尔必须true/false，数值不能字符串。\n先识别用户实际目标，遵守偏好/历史和环境，不复制示例数值。高层目标要考虑协调动作，避免无关设备或多余字段。\n规则prohibit的atoms在同房间同时为真时禁止，每一步后的状态都必须合法，例如先关闭相冲突设备再开启目标。\nrecommend为可选协同参考。结合给定环境、用户偏好和设备能力推断动作，若具名场景在preferences中有配置则使用该配置。未提供偏好时不要编造其具体值。\n一份计划最多8步。按输入candidate_count输出对应数量的候选，候选可以采取不同合法途径；不得包含解释或给自己打分。"
      },
      {
        "role": "user",
        "content": "{\"utterance\": \"把入口门锁上。\", \"intent\": {\"is_query\": false, \"goal_driven\": false, \"context_required\": false, \"target_explicit\": false, \"action_explicit\": true, \"target_types\": [], \"room\": \"hall\", \"goal\": \"将入口门锁上\"}, \"evidence\": {\"devices\": [{\"id\": \"hall.light\", \"type\": \"light\", \"room\": \"hall\", \"state\": {\"power\": false, \"brightness\": 10, \"color_temp\": 4000}, \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100], \"color_temp\": [1500, 6500]}}, {\"id\": \"hall.camera\", \"type\": \"camera\", \"room\": \"hall\", \"state\": {\"power\": false}, \"fields\": {\"power\": \"bool\"}}, {\"id\": \"hall.lock\", \"type\": \"lock\", \"room\": \"hall\", \"state\": {\"locked\": false}, \"fields\": {\"locked\": \"bool\"}}], \"context\": {\"user\": {\"id\": \"demo_user\", \"room\": \"living\", \"focus\": \"living.tv\"}, \"environment\": {\"outdoor_temperature\": 22, \"outdoor_pm10\": 20}}, \"rules\": [], \"retrieval\": {\"hops\": 0, \"knowledge_enabled\": false, \"mode\": \"flat_device_catalogue\", \"room\": \"hall\"}}, \"candidate_count\": 2}"
      }
    ],
    "temperature": 0,
    "max_tokens": 1500,
    "stream": false,
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "seed": 42
  },
  "http_status": 200,
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"plans\": [{\"actions\": [{\"device\": \"hall.lock\", \"op\": \"set\", \"field\": \"locked\", \"value\": true}]}]}"
        }
      }
    ],
    "created": 1796375394,
    "model": "cider-qwen3-4b-q4_k_m",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 33,
      "prompt_tokens": 618,
      "total_tokens": 651,
      "prompt_tokens_details": {
        "cached_tokens": 563
      }
    },
    "id": "chatcmpl-QPXsggQi7R8RqV2PQeAk41A1UxdJpz9h",
    "timings": {
      "cache_n": 563,
      "prompt_n": 55,
      "prompt_ms": 44.786,
      "prompt_per_token_ms": 0.8142909090909091,
      "prompt_per_second": 1228.0623409101058,
      "predicted_n": 33,
      "predicted_ms": 399.065,
      "predicted_per_token_ms": 12.47078125,
      "predicted_per_second": 80.1874381366444
    }
  },
  "seconds": 0.6134,
  "transport_retry": 0
}
```
