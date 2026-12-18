"""MoveMouse: talks to env_gui.py's /api/* endpoints."""
from datetime import timedelta
import logging

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator, UpdateFailed

DOMAIN = "movemouse"
PLATFORMS = [Platform.BUTTON, Platform.NUMBER, Platform.SELECT, Platform.SENSOR, Platform.SWITCH, Platform.TIME]
_LOGGER = logging.getLogger(__name__)


class MoveMouseCoordinator(DataUpdateCoordinator[dict]):
    # 30s: every poll opens a CDP connection to Edge, so faster isn't worth it
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(hass, _LOGGER, config_entry=entry, name=DOMAIN, update_interval=timedelta(seconds=30))
        self.base = f"http://{entry.data[CONF_HOST]}:{entry.data[CONF_PORT]}"
        self.session = async_get_clientsession(hass)

    async def _async_update_data(self) -> dict:
        try:
            async with self.session.get(f"{self.base}/api/state", timeout=aiohttp.ClientTimeout(total=20)) as r:
                r.raise_for_status()
                return await r.json()
        except (aiohttp.ClientError, TimeoutError) as e:
            raise UpdateFailed(f"Cannot reach env_gui.py: {e}") from e

    async def post(self, path: str, payload: dict | None = None, timeout: int = 15) -> None:
        """POST to env_gui.py, surface its error in the UI, then refresh state."""
        try:
            async with self.session.post(
                f"{self.base}{path}", json=payload or {}, timeout=aiohttp.ClientTimeout(total=timeout)
            ) as r:
                if r.status >= 400:
                    body = await r.json(content_type=None)
                    raise HomeAssistantError(body.get("error") or f"HTTP {r.status}")
        except (aiohttp.ClientError, TimeoutError, ValueError) as e:
            raise HomeAssistantError(f"env_gui.py request failed: {e}") from e
        await self.async_request_refresh()

    async def set_config(self, **values) -> None:
        await self.post("/api/config", values)


class MoveMouseEntity(CoordinatorEntity[MoveMouseCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: MoveMouseCoordinator, key: str, name: str) -> None:
        super().__init__(coordinator)
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="MoveMouse",
            configuration_url=coordinator.base,
        )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = MoveMouseCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
