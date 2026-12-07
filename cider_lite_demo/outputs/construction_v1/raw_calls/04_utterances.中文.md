最后修改：2026-12-04 17:03（Asia/Shanghai）

真实模型调用；离线DeepSeek与在线本地Qwen分开记录，不含认证头或凭据。

```json
{
  "time": "2026-12-04 17:03",
  "provider": "deepseek",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "Do not repeat conclusions. No emoji or status reports. Return only the requested JSON. 不重复结论，不输出汇报、寒暄或emoji。\n为每条中文指令写一个自然的同义改写。只输出JSON {\"items\":[{\"id\":\"C001\",\"utterance\":\"...\"}]}，必须25条ID各一次。严格保持显式程度：a保留原设备类别、房间和数值；b仍省略设备类别并保留原动作；c保持高层目标；d保留原位置或历史依赖；e保持查询。不得增加动作、约束、设备或答案；不要替换原数值。"
      },
      {
        "role": "user",
        "content": "{\"items\": [{\"id\": \"C001\", \"category\": \"a\", \"canonical\": \"打开客厅的灯。\"}, {\"id\": \"C002\", \"category\": \"a\", \"canonical\": \"把卧室空调温度设为23度。\"}, {\"id\": \"C003\", \"category\": \"a\", \"canonical\": \"关闭客厅电视。\"}, {\"id\": \"C004\", \"category\": \"a\", \"canonical\": \"书房灯亮度设为40。\"}, {\"id\": \"C005\", \"category\": \"a\", \"canonical\": \"锁上入口门。\"}, {\"id\": \"C006\", \"category\": \"b\", \"canonical\": \"打开它。\"}, {\"id\": \"C007\", \"category\": \"b\", \"canonical\": \"再亮一些。\"}, {\"id\": \"C008\", \"category\": \"b\", \"canonical\": \"把它调小声一点。\"}, {\"id\": \"C009\", \"category\": \"b\", \"canonical\": \"关掉它。\"}, {\"id\": \"C010\", \"category\": \"b\", \"canonical\": \"打开。\"}, {\"id\": \"C011\", \"category\": \"c\", \"canonical\": \"我想在客厅放松一下，帮我安排一个舒适的环境。\"}, {\"id\": \"C012\", \"category\": \"c\", \"canonical\": \"准备客厅的观影环境。\"}, {\"id\": \"C013\", \"category\": \"c\", \"canonical\": \"客厅有点闷，帮我改善一下空气和舒适度。\"}, {\"id\": \"C014\", \"category\": \"c\", \"canonical\": \"客厅太热了，帮我降温。\"}, {\"id\": \"C015\", \"category\": \"c\", \"canonical\": \"请准备入口的夜间看护环境。\"}, {\"id\": \"C016\", \"category\": \"d\", \"canonical\": \"打开这里的灯。\"}, {\"id\": \"C017\", \"category\": \"d\", \"canonical\": \"客厅灯按我平时喜欢的亮度设置。\"}, {\"id\": \"C018\", \"category\": \"d\", \"canonical\": \"把客厅空调温度恢复到今天早上的设置。\"}, {\"id\": \"C019\", \"category\": \"d\", \"canonical\": \"书房灯亮度按上一次的设置来。\"}, {\"id\": \"C020\", \"category\": \"d\", \"canonical\": \"关闭我所在房间的空调。\"}, {\"id\": \"C021\", \"category\": \"e\", \"canonical\": \"客厅灯现在亮着吗？\"}, {\"id\": \"C022\", \"category\": \"e\", \"canonical\": \"书房灯当前亮度是多少？\"}, {\"id\": \"C023\", \"category\": \"e\", \"canonical\": \"卧室空调现在设置多少度？\"}, {\"id\": \"C024\", \"category\": \"e\", \"canonical\": \"入口门现在锁了吗？\"}, {\"id\": \"C025\", \"category\": \"e\", \"canonical\": \"客厅现在的温度是多少？\"}]}"
      }
    ],
    "temperature": 0,
    "max_tokens": 3000,
    "stream": false,
    "thinking": {
      "type": "disabled"
    }
  },
  "http_status": 200,
  "response": {
    "id": "de79d31a-2991-45f7-9e2e-f00bcc8a4ea5",
    "object": "chat.completion",
    "created": 1796375004,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"items\":[{\"id\":\"C001\",\"utterance\":\"把客厅的灯打开。\"},{\"id\":\"C002\",\"utterance\":\"将卧室空调的温度调到23度。\"},{\"id\":\"C003\",\"utterance\":\"把客厅电视关掉。\"},{\"id\":\"C004\",\"utterance\":\"把书房灯的亮度调到40。\"},{\"id\":\"C005\",\"utterance\":\"把入口门锁上。\"},{\"id\":\"C006\",\"utterance\":\"把它打开。\"},{\"id\":\"C007\",\"utterance\":\"调亮一点。\"},{\"id\":\"C008\",\"utterance\":\"把它的声音调小一些。\"},{\"id\":\"C009\",\"utterance\":\"把它关掉。\"},{\"id\":\"C010\",\"utterance\":\"开一下。\"},{\"id\":\"C011\",\"utterance\":\"我想在客厅放松一下，帮我弄个舒服的环境。\"},{\"id\":\"C012\",\"utterance\":\"把客厅布置成观影环境。\"},{\"id\":\"C013\",\"utterance\":\"客厅有点闷，帮我改善一下空气和舒适度。\"},{\"id\":\"C014\",\"utterance\":\"客厅太热了，帮我降降温。\"},{\"id\":\"C015\",\"utterance\":\"请把入口布置成夜间看护环境。\"},{\"id\":\"C016\",\"utterance\":\"把这里的灯打开。\"},{\"id\":\"C017\",\"utterance\":\"客厅灯调成我平时喜欢的亮度。\"},{\"id\":\"C018\",\"utterance\":\"把客厅空调温度调回今天早上的设置。\"},{\"id\":\"C019\",\"utterance\":\"书房灯亮度按上次的设置来。\"},{\"id\":\"C020\",\"utterance\":\"把我所在房间的空调关掉。\"},{\"id\":\"C021\",\"utterance\":\"客厅灯现在是开着的吗？\"},{\"id\":\"C022\",\"utterance\":\"书房灯现在的亮度是多少？\"},{\"id\":\"C023\",\"utterance\":\"卧室空调现在设的是多少度？\"},{\"id\":\"C024\",\"utterance\":\"入口门现在是锁着的吗？\"},{\"id\":\"C025\",\"utterance\":\"客厅现在的温度是多少？\"}]}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 801,
      "completion_tokens": 413,
      "total_tokens": 1214,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 801
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 1.4545,
  "transport_retry": 0
}
```
