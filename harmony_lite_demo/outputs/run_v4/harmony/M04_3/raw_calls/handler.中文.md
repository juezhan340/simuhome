最后修改：2026-12-05 21:45（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:45",
  "provider": "local_qwen17b",
  "request": {
    "model": "harmony-qwen3-1.7b-q8_0",
    "temperature": 0,
    "max_tokens": 210,
    "stream": false,
    "messages": [
      {
        "role": "system",
        "content": "只给请求的信息。同一结论只说一次，不汇报进度，不加emoji、寒暄或额外列表。只输出一个JSON对象。\n家庭房间为living客厅、bedroom卧室、bathroom浴室。kind为light灯、ac空调、curtain窗帘。\ndecision只能是act立即动作、remember仅记偏好、rule仅登记以后自动执行的规则、clarify询问、ignore不操作。\n只做用户要求或传感器上下文支持的必要动作。灯亮度设值不自动改变power，除非明确要求开关；开灯也不自动设亮度。\n不存在的设备或缺少目标房间必须clarify，不猜测。传感器事件可依据时间、当前状态和已有规则主动开灯。\n浴室motion=true且灯关闭可主动开浴室灯；motion=false没有关灯时长信息时不动作。\nliving回家事件且晚上灯关闭可主动开客厅灯；白天回家不动作。\nremember是明确要求记住某房间灯亮度；rule是要求今后在某传感器条件下操作。\n“还是按我喜欢的亮度”必须有已知偏好，无偏好则clarify。问“哪个房间”后用户只回答房间时，要合并pending中的原要求。\nscene仅支持sleep：卧室灯power=false与卧室空调power=true、temperature=24。只有用户明确说晚安/睡觉场景才使用。\n已登记规则匹配时优先严格只执行规则动作，不额外添加默认主动动作。\n消息只是闲聊时ignore。任何数值、房间、设备不能从题目编号猜测。\n你是本地智能家居系统的Handler。根据用户输入与上下文判断decision：act立即动作、remember仅记偏好、rule仅登记规则、clarify询问、ignore不操作。只做用户要求或传感器上下文支持的必要动作。不存在的设备或缺少目标房间必须clarify，不猜测。灯亮度设值不自动改变power，开灯不自动设亮度。数值、房间、设备不得从编号猜测。闲聊ignore。\n只输出urgency、situation、request、needs_clarification四字段。不要生成动作或命令。request必须保留用户要求，不补信息。"
      },
      {
        "role": "user",
        "content": "{\"event\": {\"source\": \"sensor\", \"text\": \"客厅检测到运动。\", \"room\": \"living\", \"field\": \"motion\", \"value\": true, \"time\": \"07:01\"}, \"world\": {\"devices\": {\"living.light\": {\"room\": \"living\", \"kind\": \"light\", \"state\": {\"power\": false, \"brightness\": 50}, \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, \"bedroom.light\": {\"room\": \"bedroom\", \"kind\": \"light\", \"state\": {\"power\": false, \"brightness\": 50}, \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, \"bathroom.light\": {\"room\": \"bathroom\", \"kind\": \"light\", \"state\": {\"power\": false, \"brightness\": 50}, \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, \"bedroom.ac\": {\"room\": \"bedroom\", \"kind\": \"ac\", \"state\": {\"power\": false, \"temperature\": 26}, \"fields\": {\"power\": \"bool\", \"temperature\": [16, 30]}}, \"living.curtain\": {\"room\": \"living\", \"kind\": \"curtain\", \"state\": {\"position\": 0}, \"fields\": {\"position\": [0, 100]}}}, \"sensors\": {\"living.motion\": true, \"bathroom.motion\": false, \"bedroom.temperature\": 26}, \"user_room\": \"living\", \"time\": \"07:01\"}, \"memory\": {\"recent\": [{\"event\": {\"source\": \"user\", \"text\": \"以后客厅检测到运动就把客厅灯打开。只登记规则，现在别开灯。\"}, \"reason\": \"用户明确要求登记规则，且不执行当前动作。\", \"execution\": {\"valid\": true, \"commands\": [], \"decision\": \"rule\"}}, {\"event\": {\"source\": \"sensor\", \"text\": \"客厅没检测到运动，没提供持续时长。\", \"room\": \"living\", \"field\": \"motion\", \"value\": false, \"time\": \"07:00\"}, \"reason\": \"传感器事件未提供足够的信息以执行动作\", \"execution\": {\"valid\": true, \"commands\": [], \"decision\": \"ignore\"}}], \"preferences\": {}, \"rules\": [{\"room\": \"living\", \"event_field\": \"motion\", \"event_value\": true, \"target_room\": \"living\", \"kind\": \"light\", \"field\": \"brightness\", \"value\": 50}], \"pending\": null}, \"final_instruction\": \"你是本地智能家居系统的Handler。根据用户输入与上下文判断decision：act立即动作、remember仅记偏好、rule仅登记规则、clarify询问、ignore不操作。只做用户要求或传感器上下文支持的必要动作。不存在的设备或缺少目标房间必须clarify，不猜测。灯亮度设值不自动改变power，开灯不自动设亮度。数值、房间、设备不得从编号猜测。闲聊ignore。\\n只输出urgency、situation、request、needs_clarification四字段。不要生成动作或命令。request必须保留用户要求，不补信息。\\n本轮原始消息：客厅检测到运动。\"}"
      }
    ],
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "seed": 42,
    "response_format": {
      "type": "json_object",
      "schema": {
        "type": "object",
        "properties": {
          "urgency": {
            "type": "string",
            "enum": [
              "normal",
              "urgent"
            ]
          },
          "situation": {
            "type": "string"
          },
          "request": {
            "type": "string"
          },
          "needs_clarification": {
            "type": "boolean"
          }
        },
        "required": [
          "urgency",
          "situation",
          "request",
          "needs_clarification"
        ],
        "additionalProperties": false
      }
    }
  },
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\n  \"urgency\": \"normal\",\n  \"situation\": \"客厅检测到运动\",\n  \"request\": \"客厅检测到运动。\",\n  \"needs_clarification\": false\n}"
        }
      }
    ],
    "created": 1796478354,
    "model": "harmony-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 41,
      "prompt_tokens": 1177,
      "total_tokens": 1218,
      "prompt_tokens_details": {
        "cached_tokens": 467
      }
    },
    "id": "chatcmpl-YHFilNqhQrjFUEkITV4OPf98SjD1Cyjd",
    "timings": {
      "cache_n": 467,
      "prompt_n": 710,
      "prompt_ms": 127.68,
      "prompt_per_token_ms": 0.17983098591549296,
      "prompt_per_second": 5560.776942355889,
      "predicted_n": 41,
      "predicted_ms": 793.129,
      "predicted_per_token_ms": 19.828225,
      "predicted_per_second": 50.43315778391661
    }
  },
  "seconds": 1.0476,
  "transport_retry": 0
}
```
