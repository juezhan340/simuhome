# 扩库后文档、运行中服务、设备恢复与凭据检查

最后修改：2026-11-27 23:20（Asia/Shanghai）

同名JSON保存本次扩库后文档、运行中服务、设备恢复与凭据检查。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "time": "2026-11-27 23:20",
  "markdown": [
    {
      "document": "deploy/08_HomeGenii轻量复现_方法对应与实测结果.md",
      "local_links": 19,
      "fences_balanced": true
    },
    {
      "document": "deploy/09_HomeGenii核心接口与Agent组件说明.md",
      "local_links": 11,
      "fences_balanced": true
    },
    {
      "document": "homegenii_lite_demo/01_运行说明.md",
      "local_links": 3,
      "fences_balanced": true
    },
    {
      "document": "homegenii_lite_demo/fixtures.中文.md",
      "local_links": 0,
      "fences_balanced": true
    },
    {
      "document": "homegenii_lite_demo/core.中文.md",
      "local_links": 0,
      "fences_balanced": true
    }
  ],
  "missing_links": [],
  "running_ui_cases": 25,
  "python_script_loaded": true,
  "current_device_pairs": {
    "switch.simuhome_living_room_tv": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_main_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_side_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_purifier": {
      "ha": "on",
      "simuhome": true
    }
  },
  "current_pm10": "25",
  "current_automations": {
    "automation.simuhome_ke_ting_pm10chao_biao_zi_dong_kai_qi_jing_hua_qi": {
      "state": "on",
      "id": "simuhome_demo_pm10_purifier_20261126"
    },
    "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi": {
      "state": "off",
      "id": "homegenii_native_night_v1"
    }
  },
  "installed_script_matches_export": true,
  "config_check": {
    "result": "valid",
    "errors": null,
    "warnings": null
  },
  "credential_scan_matches": 0
}
```
