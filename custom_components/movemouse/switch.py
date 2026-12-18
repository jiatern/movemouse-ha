from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory

from . import MoveMouseEntity

DAYS = {"MON": "Monday", "TUE": "Tuesday", "WED": "Wednesday", "THU": "Thursday",
        "FRI": "Friday", "SAT": "Saturday", "SUN": "Sunday"}


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([MasterSwitch(c)] + [DaySwitch(c, d) for d in DAYS])


class MasterSwitch(MoveMouseEntity, SwitchEntity):
    _attr_icon = "mdi:mouse"

    def __init__(self, c):
        super().__init__(c, "enabled", "Master Enable")

    @property
    def is_on(self):
        return self.coordinator.data["enabled"]

    async def async_turn_on(self, **kwargs):
        await self.coordinator.set_config(ENABLED="on")

    async def async_turn_off(self, **kwargs):
        await self.coordinator.set_config(ENABLED="off")


class DaySwitch(MoveMouseEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:calendar-week"

    def __init__(self, c, day):
        super().__init__(c, f"day_{day.lower()}", f"Active {DAYS[day]}")
        self._day = day

    @property
    def is_on(self):
        return self._day in self.coordinator.data["active_days"]

    async def _set(self, on):
        days = set(self.coordinator.data["active_days"]) - {self._day}
        if on:
            days.add(self._day)
        await self.coordinator.set_config(ACTIVE_DAYS=sorted(days))  # server re-orders MON..SUN

    async def async_turn_on(self, **kwargs):
        await self._set(True)

    async def async_turn_off(self, **kwargs):
        await self._set(False)
