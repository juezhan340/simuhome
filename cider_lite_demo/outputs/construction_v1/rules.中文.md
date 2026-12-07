最后修改：2026-12-04 17:03（Asia/Shanghai）

DeepSeek第二步格式化的真实规则，后续只允许程序校验过的谓词。

```json
{
  "rules": [
    {
      "id": "r1",
      "kind": "prohibit",
      "atoms": [
        {
          "type": "ac",
          "field": "power",
          "value": true
        },
        {
          "type": "window",
          "field": "open",
          "value": true
        }
      ],
      "same_room": true,
      "explanation": "空调运行时开窗会导致冷气或暖气外泄，增加能耗并降低温控效果。"
    },
    {
      "id": "r2",
      "kind": "prohibit",
      "atoms": [
        {
          "type": "ac",
          "field": "power",
          "value": true
        },
        {
          "type": "heater",
          "field": "power",
          "value": true
        }
      ],
      "same_room": true,
      "explanation": "空调与取暖器同时运行会相互抵消温度调节效果，造成能源浪费甚至设备过载。"
    },
    {
      "id": "r3",
      "kind": "prohibit",
      "atoms": [
        {
          "type": "purifier",
          "field": "power",
          "value": true
        },
        {
          "type": "window",
          "field": "open",
          "value": true
        }
      ],
      "same_room": true,
      "explanation": "开窗通风会引入室外颗粒物，削弱净化器效果并增加其负荷。"
    },
    {
      "id": "r4",
      "kind": "recommend",
      "atoms": [
        {
          "type": "camera",
          "field": "power",
          "value": true
        },
        {
          "type": "light",
          "field": "power",
          "value": true
        }
      ],
      "same_room": true,
      "explanation": "摄像头与灯光协同可提升安防场景下的可视记录效果。"
    },
    {
      "id": "r5",
      "kind": "recommend",
      "atoms": [
        {
          "type": "light",
          "field": "power",
          "value": true
        },
        {
          "type": "blind",
          "field": "open",
          "value": true
        }
      ],
      "same_room": true,
      "explanation": "根据自然光强度联动调节百叶窗开合与灯光亮度，可兼顾采光与节能。"
    },
    {
      "id": "r6",
      "kind": "recommend",
      "atoms": [
        {
          "type": "sensor",
          "field": "temperature",
          "value": 22
        },
        {
          "type": "ac",
          "field": "power",
          "value": true
        }
      ],
      "same_room": true,
      "explanation": "温度传感器数据可用于自动调节空调温度设定，实现闭环温控。"
    }
  ]
}
```
