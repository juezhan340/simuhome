最后修改：2026-12-09 22:56（Asia/Shanghai）

# paraphrase_00：数据说明

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](paraphrase_00.json)

```json
{
  "backend": "deepseek",
  "label": "paraphrase_00",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nReturn JSON {\"rewrites\":[{\"id\":\"...\",\"command\":\"...\"}]}. Rewrite each English home command in a fresh natural style, preserving exactly the device and operation. Do not add conditions, locations, intensity, devices or parameters. No repetition, reports or emoji. Do not include entity IDs or answers."
      },
      {
        "role": "user",
        "content": "[{\"id\":\"T013\",\"command\":\"lower the guest room blinds\"},{\"id\":\"T110\",\"command\":\"raise the spare garage door\"},{\"id\":\"T099\",\"command\":\"turn off the right-side bedroom fan\"},{\"id\":\"T064\",\"command\":\"could you enable the office fan\"},{\"id\":\"T053\",\"command\":\"turn off the pool table light now\"},{\"id\":\"T114\",\"command\":\"can you turn on the kitchen floor cool light?\"},{\"id\":\"T067\",\"command\":\"lock the side gate lock\"},{\"id\":\"T044\",\"command\":\"make sure tool shed lock is unlocked\"}]"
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
  "time": "2026-12-09 22:16",
  "http_status": 200,
  "response": {
    "id": "4b55d5c3-0c2d-488b-a3cf-564009cd4da2",
    "object": "chat.completion",
    "created": 1796825813,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"rewrites\":[{\"id\":\"T013\",\"command\":\"bring the guest room blinds down\"},{\"id\":\"T110\",\"command\":\"lift the spare garage door\"},{\"id\":\"T099\",\"command\":\"shut off the right-side bedroom fan\"},{\"id\":\"T064\",\"command\":\"please activate the office fan\"},{\"id\":\"T053\",\"command\":\"switch off the pool table light now\"},{\"id\":\"T114\",\"command\":\"please switch on the kitchen floor cool light\"},{\"id\":\"T067\",\"command\":\"secure the side gate lock\"},{\"id\":\"T044\",\"command\":\"ensure the tool shed lock is unlocked\"}]}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 239,
      "completion_tokens": 129,
      "total_tokens": 368,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 239
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 1.4706
}
```
