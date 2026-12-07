"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

if event["entity_id"] == "binary_sensor.demo_door":
    memory["last_door"] = event["time"]
elif event["entity_id"] == "binary_sensor.demo_motion":
    if event["time"] - memory.get("last_door", -10000) <= 120:
        hass.services.call("notify", "demo", {"message": "开门后检测到运动"})
