最后修改：2026-11-30 17:53（Asia/Shanghai）

# deduplication：数据说明


冻结前剔除重复句式：优先保留测试，再验证，再训练；不根据模型分数筛题。

[完整JSON](deduplication.json)

```json
[
  {
    "family": "light",
    "split": "train",
    "phrase": "把{room}阅读灯关掉"
  },
  {
    "family": "climate",
    "split": "train",
    "phrase": "将{room}空调温度设为上下限中间值"
  },
  {
    "family": "climate",
    "split": "train",
    "phrase": "把{room}空调关掉"
  },
  {
    "family": "climate",
    "split": "train",
    "phrase": "将{room}的空调关闭"
  },
  {
    "family": "humidifier",
    "split": "train",
    "phrase": "{room}加湿器目标湿度调至上下限中间值"
  },
  {
    "family": "humidifier",
    "split": "train",
    "phrase": "将{room}加湿器电源关闭"
  }
]
```
