"""IntesisBox Climate Platform."""

import asyncio

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

DOMAIN = "intesisbox"
PLATFORMS = ["climate"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Load the saved entities."""
    host = entry.data[CONF_HOST]

    from . import intesisbox

    controller = intesisbox.IntesisBox(host, loop=hass.loop)
    controller.connect()

    # Wait for connection and initial state queries to complete
    timeout = 30  # 30 second timeout
    waited = 0
    while not controller.is_initialized and waited < timeout:
        await asyncio.sleep(0.1)
        waited += 0.1

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = controller

    if entry.unique_id is None:
        hass.config_entries.async_update_entry(
            entry, unique_id=controller.device_mac_address
        )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass, entry):
    """Unload a config entry."""
    controller = hass.data[DOMAIN][entry.entry_id]
    controller.stop()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
