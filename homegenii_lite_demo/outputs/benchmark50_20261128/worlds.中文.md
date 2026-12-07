# worlds：运行数据说明

最后修改：2026-11-28 18:34（Asia/Shanghai）

一个参考家庭与三个测试家庭，实体ID分离；全部为独立模拟状态，不操作真实HA。

```json
{
  "test1": {
    "entities": {
      "sensor.test1_pm10": {
        "name": "客厅PM10空气质量 air quality",
        "state": "25",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.test1_purifier": {
        "name": "客厅净化器 purifier",
        "state": "off",
        "tags": [
          "air"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test1_fan": {
        "name": "卧室风扇 fan",
        "state": "off",
        "tags": [
          "comfort"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test1_bedroom_temperature": {
        "name": "卧室温度 temperature",
        "state": "30",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test1_study_temperature": {
        "name": "书房温度 temperature",
        "state": "29",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.test1_tv": {
        "name": "电视 television",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test1_coffee": {
        "name": "咖啡机 coffee maker",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "light.test1_night": {
        "name": "夜灯 night light",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.test1_camera": {
        "name": "安防摄像头 security camera",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test1_irrigation": {
        "name": "花园浇水 irrigation",
        "state": "on",
        "tags": [
          "irrigation"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "binary_sensor.test1_door": {
        "name": "门传感器 door",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test1_motion": {
        "name": "运动传感器 motion",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "input_select.test1_home_mode": {
        "name": "家庭模式 home away",
        "state": "home",
        "tags": [],
        "attributes": {},
        "domain": "input_select"
      },
      "light.test1_hall": {
        "name": "玄关灯 hall welcome guest",
        "state": "off",
        "tags": [
          "welcome",
          "guest"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.test1_heater": {
        "name": "电暖器 heater",
        "state": "on",
        "tags": [
          "vacation_off"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test1_dehumidifier": {
        "name": "除湿机 dehumidifier",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test1_humidity": {
        "name": "卧室湿度 humidity",
        "state": "50",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test1_outdoor_temperature": {
        "name": "室外温度 outdoor temperature",
        "state": "20",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.test1_motion_2": {
        "name": "第二运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test1_motion_3": {
        "name": "第三运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test1_presence": {
        "name": "到家存在传感器 arrival presence",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "sensor.test1_tv_power": {
        "name": "电视功率 power watt",
        "state": "150",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test1_coffee_power": {
        "name": "咖啡机功率 power watt",
        "state": "1200",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.test1_smoke": {
        "name": "烟雾传感器 smoke",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test1_leak": {
        "name": "漏水传感器 water leak",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "switch.test1_main_valve": {
        "name": "总进水阀 main water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test1_garden_valve": {
        "name": "花园水阀 garden water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test1_heater_power": {
        "name": "电暖器功率",
        "state": "600",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test1_fan_power": {
        "name": "风扇功率",
        "state": "80",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      }
    },
    "weather": {
      "rain": true,
      "source": "demo_fixture"
    },
    "memory": {}
  },
  "test2": {
    "entities": {
      "sensor.test2_pm10": {
        "name": "客厅PM10空气质量 air quality",
        "state": "25",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.test2_purifier": {
        "name": "客厅净化器 purifier",
        "state": "off",
        "tags": [
          "air"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test2_fan": {
        "name": "卧室风扇 fan",
        "state": "off",
        "tags": [
          "comfort"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test2_bedroom_temperature": {
        "name": "卧室温度 temperature",
        "state": "30",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test2_study_temperature": {
        "name": "书房温度 temperature",
        "state": "29",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.test2_tv": {
        "name": "电视 television",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test2_coffee": {
        "name": "咖啡机 coffee maker",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "light.test2_night": {
        "name": "夜灯 night light",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.test2_camera": {
        "name": "安防摄像头 security camera",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test2_irrigation": {
        "name": "花园浇水 irrigation",
        "state": "on",
        "tags": [
          "irrigation"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "binary_sensor.test2_door": {
        "name": "门传感器 door",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test2_motion": {
        "name": "运动传感器 motion",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "input_select.test2_home_mode": {
        "name": "家庭模式 home away",
        "state": "home",
        "tags": [],
        "attributes": {},
        "domain": "input_select"
      },
      "light.test2_hall": {
        "name": "玄关灯 hall welcome guest",
        "state": "off",
        "tags": [
          "welcome",
          "guest"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.test2_heater": {
        "name": "电暖器 heater",
        "state": "on",
        "tags": [
          "vacation_off"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test2_dehumidifier": {
        "name": "除湿机 dehumidifier",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test2_humidity": {
        "name": "卧室湿度 humidity",
        "state": "50",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test2_outdoor_temperature": {
        "name": "室外温度 outdoor temperature",
        "state": "20",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.test2_motion_2": {
        "name": "第二运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test2_motion_3": {
        "name": "第三运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test2_presence": {
        "name": "到家存在传感器 arrival presence",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "sensor.test2_tv_power": {
        "name": "电视功率 power watt",
        "state": "150",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test2_coffee_power": {
        "name": "咖啡机功率 power watt",
        "state": "1200",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.test2_smoke": {
        "name": "烟雾传感器 smoke",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test2_leak": {
        "name": "漏水传感器 water leak",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "switch.test2_main_valve": {
        "name": "总进水阀 main water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test2_garden_valve": {
        "name": "花园水阀 garden water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test2_heater_power": {
        "name": "电暖器功率",
        "state": "600",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test2_fan_power": {
        "name": "风扇功率",
        "state": "80",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      }
    },
    "weather": {
      "rain": true,
      "source": "demo_fixture"
    },
    "memory": {}
  },
  "test3": {
    "entities": {
      "sensor.test3_pm10": {
        "name": "客厅PM10空气质量 air quality",
        "state": "25",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.test3_purifier": {
        "name": "客厅净化器 purifier",
        "state": "off",
        "tags": [
          "air"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test3_fan": {
        "name": "卧室风扇 fan",
        "state": "off",
        "tags": [
          "comfort"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test3_bedroom_temperature": {
        "name": "卧室温度 temperature",
        "state": "30",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test3_study_temperature": {
        "name": "书房温度 temperature",
        "state": "29",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.test3_tv": {
        "name": "电视 television",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test3_coffee": {
        "name": "咖啡机 coffee maker",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "light.test3_night": {
        "name": "夜灯 night light",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.test3_camera": {
        "name": "安防摄像头 security camera",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test3_irrigation": {
        "name": "花园浇水 irrigation",
        "state": "on",
        "tags": [
          "irrigation"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "binary_sensor.test3_door": {
        "name": "门传感器 door",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test3_motion": {
        "name": "运动传感器 motion",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "input_select.test3_home_mode": {
        "name": "家庭模式 home away",
        "state": "home",
        "tags": [],
        "attributes": {},
        "domain": "input_select"
      },
      "light.test3_hall": {
        "name": "玄关灯 hall welcome guest",
        "state": "off",
        "tags": [
          "welcome",
          "guest"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.test3_heater": {
        "name": "电暖器 heater",
        "state": "on",
        "tags": [
          "vacation_off"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test3_dehumidifier": {
        "name": "除湿机 dehumidifier",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test3_humidity": {
        "name": "卧室湿度 humidity",
        "state": "50",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test3_outdoor_temperature": {
        "name": "室外温度 outdoor temperature",
        "state": "20",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.test3_motion_2": {
        "name": "第二运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test3_motion_3": {
        "name": "第三运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test3_presence": {
        "name": "到家存在传感器 arrival presence",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "sensor.test3_tv_power": {
        "name": "电视功率 power watt",
        "state": "150",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test3_coffee_power": {
        "name": "咖啡机功率 power watt",
        "state": "1200",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.test3_smoke": {
        "name": "烟雾传感器 smoke",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.test3_leak": {
        "name": "漏水传感器 water leak",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "switch.test3_main_valve": {
        "name": "总进水阀 main water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.test3_garden_valve": {
        "name": "花园水阀 garden water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.test3_heater_power": {
        "name": "电暖器功率",
        "state": "600",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.test3_fan_power": {
        "name": "风扇功率",
        "state": "80",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      }
    },
    "weather": {
      "rain": true,
      "source": "demo_fixture"
    },
    "memory": {}
  },
  "reference": {
    "entities": {
      "sensor.ref_pm10": {
        "name": "客厅PM10空气质量 air quality",
        "state": "25",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.ref_purifier": {
        "name": "客厅净化器 purifier",
        "state": "off",
        "tags": [
          "air"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.ref_fan": {
        "name": "卧室风扇 fan",
        "state": "off",
        "tags": [
          "comfort"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.ref_bedroom_temperature": {
        "name": "卧室温度 temperature",
        "state": "30",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.ref_study_temperature": {
        "name": "书房温度 temperature",
        "state": "29",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "switch.ref_tv": {
        "name": "电视 television",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.ref_coffee": {
        "name": "咖啡机 coffee maker",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "light.ref_night": {
        "name": "夜灯 night light",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.ref_camera": {
        "name": "安防摄像头 security camera",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.ref_irrigation": {
        "name": "花园浇水 irrigation",
        "state": "on",
        "tags": [
          "irrigation"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "binary_sensor.ref_door": {
        "name": "门传感器 door",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.ref_motion": {
        "name": "运动传感器 motion",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "input_select.ref_home_mode": {
        "name": "家庭模式 home away",
        "state": "home",
        "tags": [],
        "attributes": {},
        "domain": "input_select"
      },
      "light.ref_hall": {
        "name": "玄关灯 hall welcome guest",
        "state": "off",
        "tags": [
          "welcome",
          "guest"
        ],
        "attributes": {},
        "domain": "light"
      },
      "switch.ref_heater": {
        "name": "电暖器 heater",
        "state": "on",
        "tags": [
          "vacation_off"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.ref_dehumidifier": {
        "name": "除湿机 dehumidifier",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.ref_humidity": {
        "name": "卧室湿度 humidity",
        "state": "50",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.ref_outdoor_temperature": {
        "name": "室外温度 outdoor temperature",
        "state": "20",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.ref_motion_2": {
        "name": "第二运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.ref_motion_3": {
        "name": "第三运动传感器 motion vote",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.ref_presence": {
        "name": "到家存在传感器 arrival presence",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "sensor.ref_tv_power": {
        "name": "电视功率 power watt",
        "state": "150",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.ref_coffee_power": {
        "name": "咖啡机功率 power watt",
        "state": "1200",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "binary_sensor.ref_smoke": {
        "name": "烟雾传感器 smoke",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "binary_sensor.ref_leak": {
        "name": "漏水传感器 water leak",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor"
      },
      "switch.ref_main_valve": {
        "name": "总进水阀 main water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "switch.ref_garden_valve": {
        "name": "花园水阀 garden water valve",
        "state": "on",
        "tags": [
          "water_valve"
        ],
        "attributes": {},
        "domain": "switch"
      },
      "sensor.ref_heater_power": {
        "name": "电暖器功率",
        "state": "600",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      },
      "sensor.ref_fan_power": {
        "name": "风扇功率",
        "state": "80",
        "tags": [],
        "attributes": {},
        "domain": "sensor"
      }
    },
    "weather": {
      "rain": true,
      "source": "demo_fixture"
    },
    "memory": {}
  }
}
```
