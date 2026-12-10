最后修改：2026-12-09 22:56（Asia/Shanghai）

# paraphrase_16：数据说明

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](paraphrase_16.json)

```json
{
  "backend": "deepseek",
  "label": "paraphrase_16",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nReturn JSON {\"rewrites\":[{\"id\":\"...\",\"command\":\"...\"}]}. Rewrite each English home command in a fresh natural style, preserving exactly the device and operation. Do not add conditions, locations, intensity, devices or parameters. No repetition, reports or emoji. Do not include entity IDs or answers."
      },
      {
        "role": "user",
        "content": "[{\"id\":\"T017\",\"command\":\"please switch off the back study light\"},{\"id\":\"T078\",\"command\":\"activate the lights in the man cave\"},{\"id\":\"T007\",\"command\":\"make sure the fence gate is locked.\"},{\"id\":\"T008\",\"command\":\"cinema room needs to be unlocked.\"},{\"id\":\"T117\",\"command\":\"time to turn deck lighting switch off.\"},{\"id\":\"T118\",\"command\":\"can you turn on stairway lights switch?\"},{\"id\":\"T023\",\"command\":\"begin vacuuming with hallway path cleaner.\"},{\"id\":\"T036\",\"command\":\"please stop left corner dirt sucker\"}]"
      }
    ],
    "temperature": 0,
    "max_tokens": 1800,
    "stream": false,
    "response_format": {
      "type": "json_object"
    },
    "thinking": {
      "type": "disabled"
    }
  },
  "time": "2026-12-09 22:17",
  "http_status": 200,
  "response": {
    "id": "49aab14a-6952-492d-8053-42f1c3a3fab4",
    "object": "chat.completion",
    "created": 1796825846,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"rewrites\":[{\"id\":\"T017\",\"command\":\"turn off the back study light\"},{\"id\":\"T078\",\"command\":\"turn on the lights in the man cave\"},{\"id\":\"T007\",\"command\":\"lock the fence gate\"},{\"id\":\"T008\",\"command\":\"unlock the cinema room\"},{\"id\":\"T117\",\"command\":\"switch off the deck lighting\"},{\"id\":\"T118\",\"command\":\"turn on the stairway lights\"},{\"id\":\"T023\",\"command\":\"start the hallway path cleaner\"},{\"id\":\"T036\",\"command\":\"stop the left corner dirt sucker\"}]}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 245,
      "completion_tokens": 124,
      "total_tokens": 369,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 245
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 0.6094
}
```
