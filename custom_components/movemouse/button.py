from homeassistant.components.button import ButtonEntity

from . import MoveMouseEntity


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([
        # Meet now clicks through Calendar -> Start meeting -> Join now -> dismiss popup, so give it time
        CallButton(c, "start_meet", "Start Meet Now", "/api/meet/start", 60, "mdi:video"),
        CallButton(c, "end_call", "End Call", "/api/meet/end", 20, "mdi:phone-hangup"),
    ])


class CallButton(MoveMouseEntity, ButtonEntity):
    def __init__(self, c, key, name, path, timeout, icon):
        super().__init__(c, key, name)
        self._path, self._timeout = path, timeout
        self._attr_icon = icon

    async def async_press(self) -> None:
        await self.coordinator.post(self._path, timeout=self._timeout)
