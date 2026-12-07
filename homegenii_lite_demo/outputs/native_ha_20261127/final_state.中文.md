# 最终HA集成、保留规则、设备恢复与凭据检查

最后修改：2026-11-27 23:04（Asia/Shanghai）

同名JSON保存本次最终HA集成、保留规则、设备恢复与凭据检查。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "time": "2026-11-27 23:04",
  "python_script_loaded": true,
  "service_registered": true,
  "devices": {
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
  "pm10": "25",
  "automations": {
    "automation.simuhome_ke_ting_pm10chao_biao_zi_dong_kai_qi_jing_hua_qi": {
      "state": "on",
      "id": "simuhome_demo_pm10_purifier_20261126"
    },
    "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi": {
      "state": "off",
      "id": "homegenii_native_night_v1"
    }
  },
  "config_check": {
    "result": "valid",
    "errors": null,
    "warnings": null
  },
  "installed_script_matches_export": true,
  "credential_scan": {
    "matches": 0,
    "files": []
  }
}
```
