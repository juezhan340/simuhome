# device_schema：数据说明

最后修改：2026-11-29 21:49（Asia/Shanghai）

本次12设备模式，无脚本执行接口或模型可读写的script memory。

[完整JSON](device_schema.json)

```json
{
  "devices": {
    "living_room_light": "客厅灯",
    "bedroom_light": "卧室灯",
    "living_room_heater": "客厅取暖器",
    "bedroom_heater": "卧室取暖器",
    "living_room_ac": "客厅空调",
    "bedroom_ac": "卧室空调",
    "living_room_television": "客厅电视",
    "coffee_maker": "咖啡机",
    "air_purifier": "空气净化器",
    "bedroom_blinds": "卧室窗帘",
    "robot_vacuum": "扫地机器人",
    "front_door_lock": "入户门锁"
  },
  "initial": {
    "living_room_light": {
      "status": "off"
    },
    "bedroom_light": {
      "status": "off"
    },
    "living_room_heater": {
      "status": "off"
    },
    "bedroom_heater": {
      "status": "off"
    },
    "living_room_ac": {
      "status": "off"
    },
    "bedroom_ac": {
      "status": "off"
    },
    "living_room_television": {
      "status": "off"
    },
    "coffee_maker": {
      "status": "off"
    },
    "air_purifier": {
      "status": "off"
    },
    "bedroom_blinds": {
      "status": "off"
    },
    "robot_vacuum": {
      "status": "off"
    },
    "front_door_lock": {
      "status": "off"
    }
  },
  "mapping": "on=激活；窗帘on打开、门锁on上锁、扫地机on清扫；仅二元status"
}
```
