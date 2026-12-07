最后修改：2026-12-04 17:03（Asia/Shanghai）

固定家庭：15个设备、4个房间、明确能力范围、人工偏好及环境状态，均为模拟材料。

```json
{
  "devices": {
    "living.light": {
      "id": "living.light",
      "type": "light",
      "room": "living",
      "state": {
        "power": false,
        "brightness": 30,
        "color_temp": 4000
      },
      "fields": {
        "power": "bool",
        "brightness": [
          0,
          100
        ],
        "color_temp": [
          1500,
          6500
        ]
      }
    },
    "bedroom.light": {
      "id": "bedroom.light",
      "type": "light",
      "room": "bedroom",
      "state": {
        "power": true,
        "brightness": 60,
        "color_temp": 4000
      },
      "fields": {
        "power": "bool",
        "brightness": [
          0,
          100
        ],
        "color_temp": [
          1500,
          6500
        ]
      }
    },
    "study.light": {
      "id": "study.light",
      "type": "light",
      "room": "study",
      "state": {
        "power": false,
        "brightness": 20,
        "color_temp": 4000
      },
      "fields": {
        "power": "bool",
        "brightness": [
          0,
          100
        ],
        "color_temp": [
          1500,
          6500
        ]
      }
    },
    "hall.light": {
      "id": "hall.light",
      "type": "light",
      "room": "hall",
      "state": {
        "power": false,
        "brightness": 10,
        "color_temp": 4000
      },
      "fields": {
        "power": "bool",
        "brightness": [
          0,
          100
        ],
        "color_temp": [
          1500,
          6500
        ]
      }
    },
    "living.ac": {
      "id": "living.ac",
      "type": "ac",
      "room": "living",
      "state": {
        "power": false,
        "temperature": 26
      },
      "fields": {
        "power": "bool",
        "temperature": [
          16,
          30
        ]
      }
    },
    "bedroom.ac": {
      "id": "bedroom.ac",
      "type": "ac",
      "room": "bedroom",
      "state": {
        "power": false,
        "temperature": 25
      },
      "fields": {
        "power": "bool",
        "temperature": [
          16,
          30
        ]
      }
    },
    "living.heater": {
      "id": "living.heater",
      "type": "heater",
      "room": "living",
      "state": {
        "power": true
      },
      "fields": {
        "power": "bool"
      }
    },
    "living.window": {
      "id": "living.window",
      "type": "window",
      "room": "living",
      "state": {
        "open": false
      },
      "fields": {
        "open": "bool"
      }
    },
    "bedroom.window": {
      "id": "bedroom.window",
      "type": "window",
      "room": "bedroom",
      "state": {
        "open": false
      },
      "fields": {
        "open": "bool"
      }
    },
    "living.blind": {
      "id": "living.blind",
      "type": "blind",
      "room": "living",
      "state": {
        "open": false
      },
      "fields": {
        "open": "bool"
      }
    },
    "living.purifier": {
      "id": "living.purifier",
      "type": "purifier",
      "room": "living",
      "state": {
        "power": false
      },
      "fields": {
        "power": "bool"
      }
    },
    "living.tv": {
      "id": "living.tv",
      "type": "tv",
      "room": "living",
      "state": {
        "power": true,
        "volume": 25
      },
      "fields": {
        "power": "bool",
        "volume": [
          0,
          100
        ]
      }
    },
    "hall.camera": {
      "id": "hall.camera",
      "type": "camera",
      "room": "hall",
      "state": {
        "power": false
      },
      "fields": {
        "power": "bool"
      }
    },
    "hall.lock": {
      "id": "hall.lock",
      "type": "lock",
      "room": "hall",
      "state": {
        "locked": false
      },
      "fields": {
        "locked": "bool"
      }
    },
    "living.sensor": {
      "id": "living.sensor",
      "type": "sensor",
      "room": "living",
      "state": {
        "temperature": 26,
        "pm10": 25
      },
      "fields": {
        "temperature": [
          -30,
          60
        ],
        "pm10": [
          0,
          1000
        ]
      }
    }
  },
  "user": {
    "id": "demo_user",
    "room": "living",
    "focus": "living.tv"
  },
  "environment": {
    "outdoor_temperature": 22,
    "outdoor_pm10": 20
  },
  "preferences": {
    "normal_living_brightness": 37,
    "morning_living_temperature": 24,
    "last_study_brightness": 63,
    "relax": {
      "brightness": 25,
      "color_temp": 2700,
      "tv_volume": 12
    },
    "movie": {
      "brightness": 15,
      "blind_open": false
    },
    "energy_saving": true
  }
}
```
