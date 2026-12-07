最后修改：2026-12-04 17:03（Asia/Shanghai）

DeepSeek实际生成的设备对常识关系，不作为在线任务的标准答案。

```json
{
  "relations": [
    {
      "left_type": "ac",
      "right_type": "window",
      "relation": "conflict",
      "explanation": "空调运行时开窗会导致冷气或暖气外泄，增加能耗并降低温控效果。"
    },
    {
      "left_type": "ac",
      "right_type": "heater",
      "relation": "conflict",
      "explanation": "空调与取暖器同时运行会相互抵消温度调节效果，造成能源浪费甚至设备过载。"
    },
    {
      "left_type": "light",
      "right_type": "blind",
      "relation": "synergy",
      "explanation": "根据自然光强度联动调节百叶窗开合与灯光亮度，可兼顾采光与节能。"
    },
    {
      "left_type": "purifier",
      "right_type": "window",
      "relation": "conflict",
      "explanation": "开窗通风会引入室外颗粒物，削弱净化器效果并增加其负荷。"
    },
    {
      "left_type": "camera",
      "right_type": "lock",
      "relation": "synergy",
      "explanation": "门锁状态变化可触发摄像头录制或布防，形成安防联动。"
    },
    {
      "left_type": "sensor",
      "right_type": "ac",
      "relation": "synergy",
      "explanation": "温度传感器数据可用于自动调节空调温度设定，实现闭环温控。"
    }
  ]
}
```
