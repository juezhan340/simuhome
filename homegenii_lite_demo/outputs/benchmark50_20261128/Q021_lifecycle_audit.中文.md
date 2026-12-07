# Q021_lifecycle_audit：运行数据说明

最后修改：2026-11-28 19:20（Asia/Shanghai）

Q021第二个完整开关周期的新增覆盖反例

```json
{
  "question_id": "Q021",
  "original_scenarios_passed": true,
  "additional_case": {
    "name": "completed_alert_then_close_and_reopen",
    "initial": {
      "binary_sensor.test1_door": "off"
    },
    "steps": [
      {
        "time": 10,
        "states": {
          "binary_sensor.test1_door": "on"
        }
      },
      {
        "time": 55,
        "states": {}
      },
      {
        "time": 56,
        "states": {
          "binary_sensor.test1_door": "off"
        }
      },
      {
        "time": 57,
        "states": {
          "binary_sensor.test1_door": "on"
        }
      },
      {
        "time": 102,
        "states": {}
      }
    ],
    "rain": null
  },
  "result": {
    "passed": false,
    "scenarios": [
      {
        "name": "completed_alert_then_close_and_reopen",
        "passed": false,
        "failure": {
          "expected_calls": [
            [
              55,
              "notify",
              "demo",
              null
            ],
            [
              102,
              "notify",
              "demo",
              null
            ]
          ],
          "actual_calls": [
            [
              55,
              "notify",
              "demo",
              null
            ]
          ],
          "state_mismatches": {}
        }
      }
    ]
  },
  "cause": "notified标记在首次提醒后为True；只监听to=on，关闭事件不执行脚本，else重置分支不可达，下一完整周期漏提醒。",
  "scope": "补充介绍模拟引擎时发现的后验复核；不修改原题目、原271场景、原答案或94%冻结记录。"
}
```
