from datetime import time

from homeassistant.components.time import TimeEntity
from homeassistant.const import EntityCategory

from . import MoveMouseEntity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([HoursTime(c, "start_time", "Start time"), HoursTime(c, "end_time", "End time")])


class HoursTime(MoveMouseEntity, TimeEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:clock-outline"

    def __init__(self, c, key, name):
        super().__init__(c, key, name)
        self._key = key

    @property
    def native_value(self):
        val = self.coordinator.data[self._key]
        try:
            return time.fromisoformat(val) if val else None
        except ValueError:  # hand-edited mouse.env
            return None

    async def async_set_value(self, value: time) -> None:
        await self.coordinator.set_config(**{self._key.upper(): value.strftime("%H:%M")})
