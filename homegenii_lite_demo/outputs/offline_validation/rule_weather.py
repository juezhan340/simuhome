"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

forecast = home.weather()
for item in devices:
    if "irrigation" in item["tags"]:
        if forecast["rain"]:
            hass.services.call("switch", "turn_off", {"entity_id": item["entity_id"]})
        else:
            hass.services.call("switch", "turn_on", {"entity_id": item["entity_id"]})
