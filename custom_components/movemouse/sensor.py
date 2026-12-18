from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfTime

from . import MoveMouseEntity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([IdleSensor(c), PresenceSensor(c), CallSensor(c)])


class IdleSensor(MoveMouseEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS
    _attr_icon = "mdi:timer-sand"

    def __init__(self, c):
        super().__init__(c, "idle_time", "Idle time")

    @property
    def native_value(self):
        sec = self.coordinator.data["idle_sec"]
        return sec if sec >= 0 else None  # -1 = idle timer unreadable

    @property
    def extra_state_attributes(self):
        return {"likely_away": self.coordinator.data["is_away"]}


class PresenceSensor(MoveMouseEntity, SensorEntity):
    _attr_icon = "mdi:account-circle"

    def __init__(self, c):
        super().__init__(c, "teams_status", "Teams status")

    @property
    def native_value(self):
        return self.coordinator.data["teams_presence"] or None


class CallSensor(MoveMouseEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = ["In call", "Idle"]
    _attr_icon = "mdi:phone"

    def __init__(self, c):
        super().__init__(c, "teams_call", "Teams call status")

    @property
    def native_value(self):
        return "In call" if self.coordinator.data["in_call"] else "Idle"

    @property
    def extra_state_attributes(self):
        return {"call_duration": self.coordinator.data["call_sec"]}
