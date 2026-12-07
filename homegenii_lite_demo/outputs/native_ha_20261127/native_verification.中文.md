# 原生事件到HA脚本再到SimuHome的四轮验收

最后修改：2026-11-27 22:58（Asia/Shanghai）

同名JSON保存本次原生事件到HA脚本再到SimuHome的四轮验收。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "trigger_method": "HA原生事件总线，未调用automation.trigger，未直接调用生成脚本",
  "runs": [
    {
      "run_id": "native-1795791499981381600-0",
      "event_input": {
        "run_id": "native-1795791499981381600-0"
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
          "run_id": "native-1795791499981381600-0",
          "result": {
            "pm10": 25.0,
            "threshold": 75.0,
            "purifier_service": "turn_off"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T14:58:20.018765+00:00",
        "context": {
          "id": "01M8ER7CPKPKPAP8QVECGZ0ZSJ",
          "parent_id": "01M8ER7CPKJF1RQGMBQREWT5ZB",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 0.9988,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T14:58:19.989503+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T14:58:18.610315+00:00",
        "last_reported": "2026-11-27T14:58:20.019011+00:00",
        "last_updated": "2026-11-27T14:58:20.019011+00:00",
        "context": {
          "id": "01M8ER7CPKPKPAP8QVECGZ0ZSJ",
          "parent_id": "01M8ER7CPKJF1RQGMBQREWT5ZB",
          "user_id": null
        }
      }
    },
    {
      "run_id": "native-1795791502688364800-1",
      "event_input": {
        "run_id": "native-1795791502688364800-1",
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
          "run_id": "native-1795791502688364800-1",
          "result": {
            "pm10": 25.0,
            "threshold": 24.0,
            "purifier_service": "turn_on"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T14:58:22.712107+00:00",
        "context": {
          "id": "01M8ER7FB5KEGPV7EAQ1D8NWB0",
          "parent_id": "01M8ER7FB3GG38D1TMBP1XYAXS",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 1.0057,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T14:58:22.694092+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T14:58:18.610315+00:00",
        "last_reported": "2026-11-27T14:58:22.712308+00:00",
        "last_updated": "2026-11-27T14:58:22.712308+00:00",
        "context": {
          "id": "01M8ER7FB5KEGPV7EAQ1D8NWB0",
          "parent_id": "01M8ER7FB3GG38D1TMBP1XYAXS",
          "user_id": null
        }
      }
    },
    {
      "run_id": "native-1795791505400211800-2",
      "event_input": {
        "run_id": "native-1795791505400211800-2",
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
          "run_id": "native-1795791505400211800-2",
          "result": {
            "pm10": 25.0,
            "threshold": 25.0,
            "purifier_service": "turn_off"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T14:58:25.445645+00:00",
        "context": {
          "id": "01M8ER7HZWG0DP7CQ9A13V2EPE",
          "parent_id": "01M8ER7HZWBKQ074FBZNJR5MFJ",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 1.0066,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T14:58:25.404737+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T14:58:18.610315+00:00",
        "last_reported": "2026-11-27T14:58:25.445818+00:00",
        "last_updated": "2026-11-27T14:58:25.445818+00:00",
        "context": {
          "id": "01M8ER7HZWG0DP7CQ9A13V2EPE",
          "parent_id": "01M8ER7HZWBKQ074FBZNJR5MFJ",
          "user_id": null
        }
      }
    },
    {
      "run_id": "native-1795791508420699600-3",
      "event_input": {
        "run_id": "native-1795791508420699600-3",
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
          "run_id": "native-1795791508420699600-3",
          "result": {
            "pm10": 25.0,
            "threshold": 26.0,
            "purifier_service": "turn_off"
          }
        },
        "origin": "LOCAL",
        "time_fired": "2026-11-27T14:58:28.442391+00:00",
        "context": {
          "id": "01M8ER7MYAF6511HXS2564BWSF",
          "parent_id": "01M8ER7MY9FS14HA4HKHRWQDFG",
          "user_id": null
        }
      },
      "passed": true,
      "seconds": 0.9993,
      "automation_state": {
        "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
        "state": "on",
        "attributes": {
          "id": "homegenii_native_night_v1",
          "last_triggered": "2026-11-27T14:58:28.427076+00:00",
          "mode": "single",
          "current": 0,
          "friendly_name": "夜间客厅设备与空气净化控制"
        },
        "last_changed": "2026-11-27T14:58:18.610315+00:00",
        "last_reported": "2026-11-27T14:58:28.442649+00:00",
        "last_updated": "2026-11-27T14:58:28.442649+00:00",
        "context": {
          "id": "01M8ER7MYAF6511HXS2564BWSF",
          "parent_id": "01M8ER7MY9FS14HA4HKHRWQDFG",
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
  "output": "homegenii_lite_demo\\outputs\\native_ha_20261127",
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
      "last_triggered": "2026-11-27T14:58:28.427076+00:00",
      "mode": "single",
      "current": 0,
      "friendly_name": "夜间客厅设备与空气净化控制"
    },
    "last_changed": "2026-11-27T14:58:29.445032+00:00",
    "last_reported": "2026-11-27T14:58:29.445032+00:00",
    "last_updated": "2026-11-27T14:58:29.445032+00:00",
    "context": {
      "id": "01M8ER7NY3FH3ZP6R1CS5QNAW1",
      "parent_id": null,
      "user_id": "f613665f7b074d75bc569d9f88b16979"
    }
  }
}
```
