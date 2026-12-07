# 原生事件到HA脚本再到SimuHome的四轮验收

最后修改：2026-11-27 23:14（Asia/Shanghai）

同名JSON保存本次原生事件到HA脚本再到SimuHome的四轮验收。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "trigger_method": "HA原生事件总线，未调用automation.trigger，未直接调用生成脚本",
  "runs": [
    {
      "run_id": "native-1795792476279280200-0",
      "event_input": {
        "run_id": "native-1795792476279280200-0"
      },
      "pm10": 25.0,
      "threshold": 75,
      "before": {
        "switch.simuhome_living_room_tv": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_side_light": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_purifier": {
          "ha": "on",
          "simuhome": true
        }
      },
      "expected": {
        "switch.simuhome_living_room_tv": "off",
        "switch.simuhome_living_room_main_light": "off",
        "switch.simuhome_living_room_side_light": "on",
        "switch.simuhome_living_room_purifier": "off"
      },
      "after": {
        "switch.simuhome_living_room_tv": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_side_light": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_purifier": {
          "ha": "off",
          "simuhome": false
        }
      },
      "completed_event": {
        "event_type": "homegenii_native_completed",
        "data": {
          "run_id": "native-1795792476279280200-0",
          "result": {
            "pm10": 25.0,
            "threshold": 75.0,
            "purifier_service": "turn_off"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T15:14:36.303394+00:00",
        "context": {
          "id": "01M8ES563YATEG3BA94JSZ92QY",
          "parent_id": "01M8ES563W24Z39ET4X5CYH7YD",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 1.0054,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T15:14:36.286993+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T15:14:34.897522+00:00",
        "last_reported": "2026-11-27T15:14:36.303622+00:00",
        "last_updated": "2026-11-27T15:14:36.303622+00:00",
        "context": {
          "id": "01M8ES563YATEG3BA94JSZ92QY",
          "parent_id": "01M8ES563W24Z39ET4X5CYH7YD",
          "user_id": null
        }
      }
    },
    {
      "run_id": "native-1795792478989698200-1",
      "event_input": {
        "run_id": "native-1795792478989698200-1",
        "threshold": 24.0
      },
      "pm10": 25.0,
      "threshold": 24.0,
      "before": {
        "switch.simuhome_living_room_tv": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_side_light": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_purifier": {
          "ha": "off",
          "simuhome": false
        }
      },
      "expected": {
        "switch.simuhome_living_room_tv": "off",
        "switch.simuhome_living_room_main_light": "off",
        "switch.simuhome_living_room_side_light": "on",
        "switch.simuhome_living_room_purifier": "on"
      },
      "after": {
        "switch.simuhome_living_room_tv": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "off",
          "simuhome": false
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
      "completed_event": {
        "event_type": "homegenii_native_completed",
        "data": {
          "run_id": "native-1795792478989698200-1",
          "result": {
            "pm10": 25.0,
            "threshold": 24.0,
            "purifier_service": "turn_on"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T15:14:39.014336+00:00",
        "context": {
          "id": "01M8ES58RMCYXD4YQ4ZR6S68CZ",
          "parent_id": "01M8ES58RJMW42VPNQDEN54ERH",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 1.0051,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T15:14:38.996824+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T15:14:34.897522+00:00",
        "last_reported": "2026-11-27T15:14:39.014564+00:00",
        "last_updated": "2026-11-27T15:14:39.014564+00:00",
        "context": {
          "id": "01M8ES58RMCYXD4YQ4ZR6S68CZ",
          "parent_id": "01M8ES58RJMW42VPNQDEN54ERH",
          "user_id": null
        }
      }
    },
    {
      "run_id": "native-1795792481703358700-2",
      "event_input": {
        "run_id": "native-1795792481703358700-2",
        "threshold": 25.0
      },
      "pm10": 25.0,
      "threshold": 25.0,
      "before": {
        "switch.simuhome_living_room_tv": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_side_light": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_purifier": {
          "ha": "on",
          "simuhome": true
        }
      },
      "expected": {
        "switch.simuhome_living_room_tv": "off",
        "switch.simuhome_living_room_main_light": "off",
        "switch.simuhome_living_room_side_light": "on",
        "switch.simuhome_living_room_purifier": "off"
      },
      "after": {
        "switch.simuhome_living_room_tv": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_side_light": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_purifier": {
          "ha": "off",
          "simuhome": false
        }
      },
      "completed_event": {
        "event_type": "homegenii_native_completed",
        "data": {
          "run_id": "native-1795792481703358700-2",
          "result": {
            "pm10": 25.0,
            "threshold": 25.0,
            "purifier_service": "turn_off"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T15:14:41.726838+00:00",
        "context": {
          "id": "01M8ES5BDETWCA1KW2RTMCZ2TN",
          "parent_id": "01M8ES5BDCQWAGGVSSAV7SRKSV",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 1.0042,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T15:14:41.710651+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T15:14:34.897522+00:00",
        "last_reported": "2026-11-27T15:14:41.727061+00:00",
        "last_updated": "2026-11-27T15:14:41.727061+00:00",
        "context": {
          "id": "01M8ES5BDETWCA1KW2RTMCZ2TN",
          "parent_id": "01M8ES5BDCQWAGGVSSAV7SRKSV",
          "user_id": null
        }
      }
    },
    {
      "run_id": "native-1795792484715552500-3",
      "event_input": {
        "run_id": "native-1795792484715552500-3",
        "threshold": 26.0
      },
      "pm10": 25.0,
      "threshold": 26.0,
      "before": {
        "switch.simuhome_living_room_tv": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_side_light": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_purifier": {
          "ha": "on",
          "simuhome": true
        }
      },
      "expected": {
        "switch.simuhome_living_room_tv": "off",
        "switch.simuhome_living_room_main_light": "off",
        "switch.simuhome_living_room_side_light": "on",
        "switch.simuhome_living_room_purifier": "off"
      },
      "after": {
        "switch.simuhome_living_room_tv": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_main_light": {
          "ha": "off",
          "simuhome": false
        },
        "switch.simuhome_living_room_side_light": {
          "ha": "on",
          "simuhome": true
        },
        "switch.simuhome_living_room_purifier": {
          "ha": "off",
          "simuhome": false
        }
      },
      "completed_event": {
        "event_type": "homegenii_native_completed",
        "data": {
          "run_id": "native-1795792484715552500-3",
          "result": {
            "pm10": 25.0,
            "threshold": 26.0,
            "purifier_service": "turn_off"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T15:14:44.741603+00:00",
        "context": {
          "id": "01M8ES5EBJ587ZYC8RAWNT47HQ",
          "parent_id": "01M8ES5EBHFFK9HV4Z3VGQ7YNJ",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 1.0058,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T15:14:44.723265+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T15:14:34.897522+00:00",
        "last_reported": "2026-11-27T15:14:44.741854+00:00",
        "last_updated": "2026-11-27T15:14:44.741854+00:00",
        "context": {
          "id": "01M8ES5EBJ587ZYC8RAWNT47HQ",
          "parent_id": "01M8ES5EBHFFK9HV4Z3VGQ7YNJ",
          "user_id": null
        }
      }
    }
  ],
  "passed": true,
  "restored": {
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
  "output": "homegenii_lite_demo\\outputs\\native_ha_25rules_20261127",
  "before": {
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
  "sensor_before": {
    "entity_id": "sensor.simuhome_living_room_pm10",
    "state": "25",
    "attributes": {
      "state_class": "measurement",
      "unit_of_measurement": "μg/m³",
      "device_class": "pm10",
      "friendly_name": "living_room PM10"
    },
    "last_changed": "2026-11-27T14:54:10.603176+00:00",
    "last_reported": "2026-11-27T14:54:10.603176+00:00",
    "last_updated": "2026-11-27T14:54:10.603176+00:00",
    "context": {
      "id": "01M8EQZS5BXE34H2QGR2KB1PNF",
      "parent_id": null,
      "user_id": null
    }
  },
  "sensor_after": {
    "entity_id": "sensor.simuhome_living_room_pm10",
    "state": "25",
    "attributes": {
      "state_class": "measurement",
      "unit_of_measurement": "μg/m³",
      "device_class": "pm10",
      "friendly_name": "living_room PM10"
    },
    "last_changed": "2026-11-27T14:54:10.603176+00:00",
    "last_reported": "2026-11-27T14:54:10.603176+00:00",
    "last_updated": "2026-11-27T14:54:10.603176+00:00",
    "context": {
      "id": "01M8EQZS5BXE34H2QGR2KB1PNF",
      "parent_id": null,
      "user_id": null
    }
  },
  "automation_final": {
    "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
    "state": "off",
    "attributes": {
      "id": "homegenii_native_night_v1",
      "last_triggered": "2026-11-27T15:14:44.723265+00:00",
      "mode": "single",
      "current": 0,
      "friendly_name": "夜间客厅设备与空气净化控制"
    },
    "last_changed": "2026-11-27T15:14:45.742096+00:00",
    "last_reported": "2026-11-27T15:14:45.742096+00:00",
    "last_updated": "2026-11-27T15:14:45.742096+00:00",
    "context": {
      "id": "01M8ES5FBDP14FRRRYF53GQ10G",
      "parent_id": null,
      "user_id": "f613665f7b074d75bc569d9f88b16979"
    }
  }
}
```
