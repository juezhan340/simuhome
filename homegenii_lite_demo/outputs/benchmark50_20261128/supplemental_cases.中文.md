# supplemental_cases：运行数据说明

最后修改：2026-11-28 18:38（Asia/Shanghai）

原50题完成后增加的覆盖复核输入：异构聚合、分散功率和同刻事件。先保存输入再执行，不回送模型，不替换原271场景。

```json
{
  "Q001": [],
  "Q002": [],
  "Q003": [],
  "Q004": [],
  "Q005": [],
  "Q006": [],
  "Q007": [],
  "Q008": [],
  "Q009": [],
  "Q010": [],
  "Q011": [],
  "Q012": [],
  "Q013": [],
  "Q014": [],
  "Q015": [],
  "Q016": [],
  "Q017": [],
  "Q018": [],
  "Q019": [],
  "Q020": [],
  "Q021": [],
  "Q022": [],
  "Q023": [],
  "Q024": [],
  "Q025": [],
  "Q026": [],
  "Q027": [],
  "Q028": [],
  "Q029": [],
  "Q030": [],
  "Q031": [
    {
      "name": "simultaneous_not_strictly_later",
      "initial": {
        "binary_sensor.test1_presence": "off",
        "binary_sensor.test1_motion": "off"
      },
      "steps": [
        {
          "time": 10,
          "states": {
            "binary_sensor.test1_presence": "on",
            "binary_sensor.test1_motion": "on"
          }
        }
      ],
      "rain": null
    }
  ],
  "Q032": [
    {
      "name": "simultaneous_not_strictly_later",
      "initial": {
        "binary_sensor.test2_door": "off",
        "binary_sensor.test2_presence": "off"
      },
      "steps": [
        {
          "time": 10,
          "states": {
            "binary_sensor.test2_door": "on",
            "binary_sensor.test2_presence": "on"
          }
        }
      ],
      "rain": null
    }
  ],
  "Q033": [
    {
      "name": "simultaneous_not_strictly_later",
      "initial": {
        "binary_sensor.test3_motion": "off",
        "binary_sensor.test3_presence": "off"
      },
      "steps": [
        {
          "time": 10,
          "states": {
            "binary_sensor.test3_motion": "on",
            "binary_sensor.test3_presence": "on"
          }
        }
      ],
      "rain": null
    }
  ],
  "Q034": [
    {
      "name": "simultaneous_not_strictly_later",
      "initial": {
        "binary_sensor.test1_presence": "off",
        "binary_sensor.test1_door": "off"
      },
      "steps": [
        {
          "time": 10,
          "states": {
            "binary_sensor.test1_presence": "on",
            "binary_sensor.test1_door": "on"
          }
        }
      ],
      "rain": null
    }
  ],
  "Q035": [
    {
      "name": "simultaneous_not_strictly_later",
      "initial": {
        "binary_sensor.test2_door": "off",
        "binary_sensor.test2_motion": "off"
      },
      "steps": [
        {
          "time": 10,
          "states": {
            "binary_sensor.test2_door": "on",
            "binary_sensor.test2_motion": "on"
          }
        }
      ],
      "rain": null
    }
  ],
  "Q036": [],
  "Q037": [],
  "Q038": [],
  "Q039": [],
  "Q040": [],
  "Q041": [
    {
      "name": "heterogeneous_0",
      "initial": {
        "sensor.test1_bedroom_temperature": "25",
        "sensor.test1_study_temperature": "35"
      },
      "steps": [
        {
          "time": 58200,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_1",
      "initial": {
        "sensor.test1_bedroom_temperature": "33",
        "sensor.test1_study_temperature": "23"
      },
      "steps": [
        {
          "time": 58200,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_2",
      "initial": {
        "sensor.test1_bedroom_temperature": "27",
        "sensor.test1_study_temperature": "31"
      },
      "steps": [
        {
          "time": 58200,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q042": [
    {
      "name": "heterogeneous_0",
      "initial": {
        "sensor.test2_bedroom_temperature": "30",
        "sensor.test2_study_temperature": "33"
      },
      "steps": [
        {
          "time": 62100,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_1",
      "initial": {
        "sensor.test2_bedroom_temperature": "33",
        "sensor.test2_study_temperature": "30"
      },
      "steps": [
        {
          "time": 62100,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_2",
      "initial": {
        "sensor.test2_bedroom_temperature": "31",
        "sensor.test2_study_temperature": "30"
      },
      "steps": [
        {
          "time": 62100,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q043": [
    {
      "name": "heterogeneous_0",
      "initial": {
        "sensor.test3_bedroom_temperature": "26",
        "sensor.test3_study_temperature": "23"
      },
      "steps": [
        {
          "time": 66000,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_1",
      "initial": {
        "sensor.test3_bedroom_temperature": "23",
        "sensor.test3_study_temperature": "26"
      },
      "steps": [
        {
          "time": 66000,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_2",
      "initial": {
        "sensor.test3_bedroom_temperature": "25",
        "sensor.test3_study_temperature": "26"
      },
      "steps": [
        {
          "time": 66000,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q044": [
    {
      "name": "heterogeneous_0",
      "initial": {
        "sensor.test1_bedroom_temperature": "106",
        "sensor.test1_outdoor_temperature": "100"
      },
      "steps": [
        {
          "time": 59100,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_1",
      "initial": {
        "sensor.test1_bedroom_temperature": "10",
        "sensor.test1_outdoor_temperature": "17"
      },
      "steps": [
        {
          "time": 59100,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_2",
      "initial": {
        "sensor.test1_bedroom_temperature": "107",
        "sensor.test1_outdoor_temperature": "100"
      },
      "steps": [
        {
          "time": 59100,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q045": [
    {
      "name": "heterogeneous_0",
      "initial": {
        "binary_sensor.test2_motion": "on",
        "binary_sensor.test2_motion_2": "off",
        "binary_sensor.test2_motion_3": "on"
      },
      "steps": [
        {
          "time": 63000,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_1",
      "initial": {
        "binary_sensor.test2_motion": "off",
        "binary_sensor.test2_motion_2": "on",
        "binary_sensor.test2_motion_3": "on"
      },
      "steps": [
        {
          "time": 63000,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "heterogeneous_2",
      "initial": {
        "binary_sensor.test2_motion": "off",
        "binary_sensor.test2_motion_2": "off",
        "binary_sensor.test2_motion_3": "on"
      },
      "steps": [
        {
          "time": 63000,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q046": [
    {
      "name": "distributed_sum_-1",
      "initial": {
        "sensor.test1_coffee_power": "450",
        "sensor.test1_heater_power": "449",
        "switch.test1_heater": "on"
      },
      "steps": [
        {
          "time": 30,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_0",
      "initial": {
        "sensor.test1_coffee_power": "450",
        "sensor.test1_heater_power": "450",
        "switch.test1_heater": "on"
      },
      "steps": [
        {
          "time": 30,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_1",
      "initial": {
        "sensor.test1_coffee_power": "451",
        "sensor.test1_heater_power": "450",
        "switch.test1_heater": "on"
      },
      "steps": [
        {
          "time": 30,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q047": [
    {
      "name": "distributed_sum_-1",
      "initial": {
        "sensor.test2_heater_power": "550",
        "sensor.test2_fan_power": "549",
        "switch.test2_fan": "on"
      },
      "steps": [
        {
          "time": 45,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_0",
      "initial": {
        "sensor.test2_heater_power": "550",
        "sensor.test2_fan_power": "550",
        "switch.test2_fan": "on"
      },
      "steps": [
        {
          "time": 45,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_1",
      "initial": {
        "sensor.test2_heater_power": "551",
        "sensor.test2_fan_power": "550",
        "switch.test2_fan": "on"
      },
      "steps": [
        {
          "time": 45,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q048": [
    {
      "name": "distributed_sum_-1",
      "initial": {
        "sensor.test3_tv_power": "650",
        "sensor.test3_fan_power": "649",
        "switch.test3_fan": "on"
      },
      "steps": [
        {
          "time": 60,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_0",
      "initial": {
        "sensor.test3_tv_power": "650",
        "sensor.test3_fan_power": "650",
        "switch.test3_fan": "on"
      },
      "steps": [
        {
          "time": 60,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_1",
      "initial": {
        "sensor.test3_tv_power": "651",
        "sensor.test3_fan_power": "650",
        "switch.test3_fan": "on"
      },
      "steps": [
        {
          "time": 60,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q049": [
    {
      "name": "distributed_sum_-1",
      "initial": {
        "sensor.test1_tv_power": "501",
        "sensor.test1_coffee_power": "499",
        "sensor.test1_heater_power": "499",
        "switch.test1_heater": "on"
      },
      "steps": [
        {
          "time": 75,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_0",
      "initial": {
        "sensor.test1_tv_power": "500",
        "sensor.test1_coffee_power": "500",
        "sensor.test1_heater_power": "500",
        "switch.test1_heater": "on"
      },
      "steps": [
        {
          "time": 75,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_1",
      "initial": {
        "sensor.test1_tv_power": "501",
        "sensor.test1_coffee_power": "500",
        "sensor.test1_heater_power": "500",
        "switch.test1_heater": "on"
      },
      "steps": [
        {
          "time": 75,
          "states": {}
        }
      ],
      "rain": null
    }
  ],
  "Q050": [
    {
      "name": "distributed_sum_-1",
      "initial": {
        "sensor.test2_tv_power": "850",
        "sensor.test2_coffee_power": "849",
        "switch.test2_coffee": "on"
      },
      "steps": [
        {
          "time": 90,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_0",
      "initial": {
        "sensor.test2_tv_power": "850",
        "sensor.test2_coffee_power": "850",
        "switch.test2_coffee": "on"
      },
      "steps": [
        {
          "time": 90,
          "states": {}
        }
      ],
      "rain": null
    },
    {
      "name": "distributed_sum_1",
      "initial": {
        "sensor.test2_tv_power": "851",
        "sensor.test2_coffee_power": "850",
        "switch.test2_coffee": "on"
      },
      "steps": [
        {
          "time": 90,
          "states": {}
        }
      ],
      "rain": null
    }
  ]
}
```
