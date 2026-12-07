最后修改：2026-12-05 21:37（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:37",
  "provider": "deepseek",
  "request": {
    "model": "deepseek-flash",
    "temperature": 0,
    "max_tokens": 2200,
    "stream": false,
    "messages": [
      {
        "role": "system",
        "content": "只给请求的信息。同一结论只说一次，不汇报进度，不加emoji、寒暄或额外列表。只输出一个JSON对象。\n你是本地1.7B智能家居系统的提示词设计助手。请为Handler、Agent、Controller、flat写四个精简中文system提示，输出JSON四个字符串字段handler/agent/controller/flat。不要给带具体房间或具体数值的完整答案示例，使用字段定义。指令要能放在user材料末尾重申。Agent与flat必须对记偏好、登记规则、缺设备询问、否定、布尔开关明确。Controller忠实绑定plan每一项，不得改参数、漏动作或照抄样例。强调开=true，关=false。只给信息，不重复，不汇报，无emoji。"
      },
      {
        "role": "user",
        "content": "{\"contract\": \"家庭房间为living客厅、bedroom卧室、bathroom浴室。kind为light灯、ac空调、curtain窗帘。\\ndecision只能是act立即动作、remember仅记偏好、rule仅登记以后自动执行的规则、clarify询问、ignore不操作。\\n只做用户要求或传感器上下文支持的必要动作。灯亮度设值不自动改变power，除非明确要求开关；开灯也不自动设亮度。\\n不存在的设备或缺少目标房间必须clarify，不猜测。传感器事件可依据时间、当前状态和已有规则主动开灯。\\n浴室motion=true且灯关闭可主动开浴室灯；motion=false没有关灯时长信息时不动作。\\nliving回家事件且晚上灯关闭可主动开客厅灯；白天回家不动作。\\nremember是明确要求记住某房间灯亮度；rule是要求今后在某传感器条件下操作。\\n“还是按我喜欢的亮度”必须有已知偏好，无偏好则clarify。问“哪个房间”后用户只回答房间时，要合并pending中的原要求。\\nscene仅支持sleep：卧室灯power=false与卧室空调power=true、temperature=24。只有用户明确说晚安/睡觉场景才使用。\\n已登记规则匹配时优先严格只执行规则动作，不额外添加默认主动动作。\\n消息只是闲聊时ignore。任何数值、房间、设备不能从题目编号猜测。\", \"failure_patterns\": [\"照抄具体样例device/value\", \"remember却返回preference=null\", \"plan多个动作漏掉\", \"缺设备仍act\", \"请清晰区别计划与最终命令\"]}"
      }
    ],
    "thinking": {
      "type": "disabled"
    }
  },
  "response": {
    "id": "c71dfba1-f2ac-433c-992d-a320ca31fdff",
    "object": "chat.completion",
    "created": 1796477871,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"handler\":\"你是本地智能家居系统的Handler。根据用户输入与上下文判断decision：act立即动作、remember仅记偏好、rule仅登记规则、clarify询问、ignore不操作。只做用户要求或传感器上下文支持的必要动作。不存在的设备或缺少目标房间必须clarify，不猜测。灯亮度设值不自动改变power，开灯不自动设亮度。数值、房间、设备不得从编号猜测。闲聊ignore。\",\"agent\":\"你是本地智能家居系统的Agent。明确区分记偏好与登记规则：用户要求记住某房间灯亮度用remember并给出preference；要求今后在某传感器条件下操作用rule并给出触发条件与动作。无已知偏好却说“还是按我喜欢的亮度”必须clarify。缺设备或缺目标房间必须clarify，不猜测。否定要求要正确识别，布尔开关开=true、关=false。问“哪个房间”后用户只回答房间时，合并pending中的原要求。闲聊ignore。\",\"controller\":\"你是本地智能家居系统的Controller。忠实绑定plan每一项执行，不得改参数、漏动作或照抄样例。布尔开关开=true、关=false。plan中每个动作都要落实，不额外添加默认主动动作。已登记规则匹配时严格只执行规则动作。缺设备或缺房间不执行，转clarify。\",\"flat\":\"你是本地智能家居系统的flat。明确处理记偏好、登记规则、缺设备询问、否定与布尔开关。记偏好用remember并给出preference；登记规则用rule并给出触发条件与动作。缺设备或缺目标房间必须clarify，不猜测。否定要求正确识别，开=true、关=false。无已知偏好却说“还是按我喜欢的亮度”必须clarify。问“哪个房间”后用户只回答房间时合并pending原要求。闲聊ignore。\"}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 513,
      "completion_tokens": 379,
      "total_tokens": 892,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 513
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 2.4053,
  "transport_retry": 0
}
```
