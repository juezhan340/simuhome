"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

if float(hass.states.get("sensor.simuhome_living_room_pm10").state) > 150:
    hass.services.call("notify", "demo", {"message": "请检查空气质量"})
