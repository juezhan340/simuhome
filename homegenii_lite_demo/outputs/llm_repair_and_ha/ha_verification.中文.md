# 生成动作的HA与SimuHome验证

最后修改：2026-11-27 21:48（Asia/Shanghai）

同名JSON保存本次生成动作的HA与SimuHome验证。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "scope": "本地脚本触发后，将生成动作经HA/MQTT施加到现有SimuHome；未部署持久化HA规则",
  "before": {
    "ha": "on",
    "simuhome": true
  },
  "baseline": {
    "ha": "off",
    "simuhome": false
  },
  "after_generated_action": {
    "ha": "on",
    "simuhome": true
  },
  "passed": true,
  "restored": {
    "ha": "on",
    "simuhome": true
  }
}
```
