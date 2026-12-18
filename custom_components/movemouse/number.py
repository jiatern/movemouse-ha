from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfTime

from . import MoveMouseEntity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([TimingNumber(c, "check_interval", "Check interval"),
                        TimingNumber(c, "idle_pause", "Idle pause")])


class TimingNumber(MoveMouseEntity, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX
    _attr_native_min_value = 1
    _attr_native_max_value = 86400
    _attr_native_step = 1
    _attr_native_unit_of_measurement = UnitOfTime.SECONDS
    _attr_icon = "mdi:timer-cog-outline"

    def __init__(self, c, key, name):
        super().__init__(c, key, name)
        self._key = key

    @property
    def native_value(self):
        return self.coordinator.data[self._key]

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.set_config(**{self._key.upper(): int(value)})
