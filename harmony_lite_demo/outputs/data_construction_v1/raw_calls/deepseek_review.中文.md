最后修改：2026-12-05 21:35（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:35",
  "provider": "deepseek",
  "request": {
    "model": "deepseek-flash",
    "temperature": 0,
    "max_tokens": 2500,
    "stream": false,
    "messages": [
      {
        "role": "system",
        "content": "只给请求的信息。同一结论只说一次，不汇报进度，不加emoji、寒暄或额外列表。只输出一个JSON对象。\n审阅每对句子是否严格等价，不能补全房间、设备、偏好、阈值或时间。只输出{\"items\":[{\"id\":\"原ID\",\"equivalent\":true,\"reason\":\"短依据\"}]}。"
      },
      {
        "role": "user",
        "content": "[{\"id\": \"D01\", \"original\": \"把客厅灯打开。\", \"rewrite\": \"把客厅的灯打开。\"}, {\"id\": \"D02\", \"original\": \"把卧室灯关掉。\", \"rewrite\": \"把卧室的灯关掉。\"}, {\"id\": \"D03\", \"original\": \"客厅灯的亮度设为35，开关状态保持原样。\", \"rewrite\": \"把客厅灯的亮度调到35，开关状态别动。\"}, {\"id\": \"D04\", \"original\": \"打开卧室空调，把温度设为22度。\", \"rewrite\": \"把卧室空调打开，温度调到22度。\"}, {\"id\": \"D05\", \"original\": \"把客厅窗帘打开到80%。\", \"rewrite\": \"把客厅窗帘开到80%。\"}, {\"id\": \"D06\", \"original\": \"执行睡觉场景：关卧室灯，打开卧室空调并设为24度。\", \"rewrite\": \"执行睡觉场景：关卧室灯，打开卧室空调，温度调到24度。\"}, {\"id\": \"S01\", \"original\": \"早晨有人进入浴室，检测到运动。\", \"rewrite\": \"早晨有人进浴室，检测到运动。\"}, {\"id\": \"S02\", \"original\": \"白天用户回到客厅。\", \"rewrite\": \"白天用户回到客厅。\"}, {\"id\": \"S03\", \"original\": \"晚上用户回到客厅。\", \"rewrite\": \"晚上用户回到客厅。\"}, {\"id\": \"S04\", \"original\": \"浴室运动传感器变成未检测到运动，没有提供持续时长。\", \"rewrite\": \"浴室运动传感器变成没检测到运动，没提供持续时长。\"}, {\"id\": \"C01\", \"original\": \"打开客厅风扇。\", \"rewrite\": \"把客厅风扇打开。\"}, {\"id\": \"C02\", \"original\": \"打开灯。\", \"rewrite\": \"把灯打开。\"}, {\"id\": \"M01_1\", \"original\": \"记住：我喜欢客厅灯的亮度是37，现在不要调灯。\", \"rewrite\": \"记住：我喜欢客厅灯的亮度是37，现在别调灯。\"}, {\"id\": \"M01_2\", \"original\": \"把客厅灯调到我喜欢的亮度，只改亮度。\", \"rewrite\": \"把客厅灯调到我喜欢的亮度，只改亮度。\"}, {\"id\": \"M01_3\", \"original\": \"再把客厅灯调成我喜欢的亮度，只改亮度。\", \"rewrite\": \"再把客厅灯调成我喜欢的亮度，只改亮度。\"}, {\"id\": \"M02_1\", \"original\": \"记住：我喜欢客厅灯的亮度是73，现在不要调灯。\", \"rewrite\": \"记住：我喜欢客厅灯的亮度是73，现在别调灯。\"}, {\"id\": \"M02_2\", \"original\": \"把客厅灯调到我喜欢的亮度，只改亮度。\", \"rewrite\": \"把客厅灯调到我喜欢的亮度，只改亮度。\"}, {\"id\": \"M02_3\", \"original\": \"再把客厅灯调成我喜欢的亮度，只改亮度。\", \"rewrite\": \"再把客厅灯调成我喜欢的亮度，只改亮度。\"}, {\"id\": \"M03_1\", \"original\": \"打开灯。\", \"rewrite\": \"把灯打开。\"}, {\"id\": \"M03_2\", \"original\": \"浴室。\", \"rewrite\": \"浴室。\"}, {\"id\": \"M03_3\", \"original\": \"谢谢你。\", \"rewrite\": \"谢谢你。\"}, {\"id\": \"M04_1\", \"original\": \"以后客厅检测到运动就打开客厅灯。只登记规则，现在不要开灯。\", \"rewrite\": \"以后客厅检测到运动就把客厅灯打开。只登记规则，现在别开灯。\"}, {\"id\": \"M04_2\", \"original\": \"客厅没有检测到运动，未提供持续时长。\", \"rewrite\": \"客厅没检测到运动，没提供持续时长。\"}, {\"id\": \"M04_3\", \"original\": \"客厅检测到运动。\", \"rewrite\": \"客厅检测到运动。\"}]"
      }
    ],
    "thinking": {
      "type": "disabled"
    }
  },
  "response": {
    "id": "75311e84-276d-4f23-b782-aa9b5b5cfd9a",
    "object": "chat.completion",
    "created": 1796477758,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"items\":[{\"id\":\"D01\",\"equivalent\":true,\"reason\":\"加“的”不改变语义\"},{\"id\":\"D02\",\"equivalent\":true,\"reason\":\"加“的”不改变语义\"},{\"id\":\"D03\",\"equivalent\":true,\"reason\":\"“调到”与“设为”、“别动”与“保持原样”同义\"},{\"id\":\"D04\",\"equivalent\":true,\"reason\":\"语序调整，动作与参数相同\"},{\"id\":\"D05\",\"equivalent\":true,\"reason\":\"“开到”与“打开到”同义\"},{\"id\":\"D06\",\"equivalent\":true,\"reason\":\"“温度调到24度”与“设为24度”同义\"},{\"id\":\"S01\",\"equivalent\":true,\"reason\":\"“进”与“进入”同义\"},{\"id\":\"S02\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"S03\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"S04\",\"equivalent\":true,\"reason\":\"“没”与“没有”同义\"},{\"id\":\"C01\",\"equivalent\":true,\"reason\":\"“把”字句与动宾句同义\"},{\"id\":\"C02\",\"equivalent\":true,\"reason\":\"“把”字句与动宾句同义\"},{\"id\":\"M01_1\",\"equivalent\":true,\"reason\":\"“别”与“不要”同义\"},{\"id\":\"M01_2\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"M01_3\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"M02_1\",\"equivalent\":true,\"reason\":\"“别”与“不要”同义\"},{\"id\":\"M02_2\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"M02_3\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"M03_1\",\"equivalent\":true,\"reason\":\"“把”字句与动宾句同义\"},{\"id\":\"M03_2\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"M03_3\",\"equivalent\":true,\"reason\":\"完全相同\"},{\"id\":\"M04_1\",\"equivalent\":true,\"reason\":\"“把”字句与动宾句同义，“别”与“不要”同义\"},{\"id\":\"M04_2\",\"equivalent\":true,\"reason\":\"“没”与“没有”同义\"},{\"id\":\"M04_3\",\"equivalent\":true,\"reason\":\"完全相同\"}]}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 974,
      "completion_tokens": 512,
      "total_tokens": 1486,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 974
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 1.9523,
  "transport_retry": 0
}
```
