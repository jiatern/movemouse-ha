from homeassistant.components.select import SelectEntity

from . import MoveMouseEntity

# Mirrors TEAMS_STATUSES in env_gui.py
OPTIONS = ["Available", "Busy", "Do not disturb", "Be right back", "Appear away", "Appear offline"]
# Presence badge shows "Away"/"Offline" for the "Appear ..." choices
DISPLAYED = {"Away": "Appear away", "Offline": "Appear offline"}


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([TeamsStatusSelect(entry.runtime_data)])


class TeamsStatusSelect(MoveMouseEntity, SelectEntity):
    _attr_options = OPTIONS
    _attr_icon = "mdi:account-switch"

    def __init__(self, c):
        super().__init__(c, "set_teams_status", "Set Teams status")

    @property
    def current_option(self):
        p = self.coordinator.data["teams_presence"]
        p = DISPLAYED.get(p, p)
        return p if p in OPTIONS else None  # e.g. "In a call" has no matching choice

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.post("/api/status", {"status": option}, timeout=30)
