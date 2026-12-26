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

    async def async_turn_on(self, **kwargs):
        await self.coordinator.set_day(self._day, True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.set_day(self._day, False)
