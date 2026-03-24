from __future__ import annotations

from dataclasses import dataclass
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.typing import ConfigType

from .const import (
    CONF_NAME,
    CONF_SCAN_INTERVAL,
    CONF_SELECTED_SENSORS,
    CONF_TIMEOUT,
    CONF_UNIT_ID,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TIMEOUT,
    DOMAIN,
    PLATFORMS,
    get_selected_sensor_descriptions,
    get_selected_sensor_keys,
)
from .coordinator import LE03MWCoordinator
from .modbus_client import ModbusTcpClient, ModbusTransportError

_LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class FFRuntimeData:
    client: ModbusTcpClient
    coordinator: LE03MWCoordinator
    selected_sensor_keys: tuple[str, ...]


FFConfigEntry = ConfigEntry[FFRuntimeData]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    return True


async def _async_remove_deselected_sensor_entities(
    hass: HomeAssistant,
    entry: ConfigEntry,
    selected_sensor_keys: tuple[str, ...],
) -> None:
    registry = er.async_get(hass)
    selected_unique_ids = {f"{entry.entry_id}_{key}" for key in selected_sensor_keys}

    for entity_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if entity_entry.domain != "sensor":
            continue
        if entity_entry.unique_id in selected_unique_ids:
            continue
        _LOGGER.info(
            "FF LE-03MW: usuwam odznaczoną encję z rejestru: %s (%s)",
            entity_entry.entity_id,
            entity_entry.unique_id,
        )
        registry.async_remove(entity_entry.entity_id)


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_setup_entry(hass: HomeAssistant, entry: FFConfigEntry) -> bool:
    host = entry.data[CONF_HOST]
    port = int(entry.data[CONF_PORT])
    unit_id = int(entry.data[CONF_UNIT_ID])
    timeout = float(entry.options.get(CONF_TIMEOUT, entry.data.get(CONF_TIMEOUT, DEFAULT_TIMEOUT)))
    scan_interval = int(entry.options.get(CONF_SCAN_INTERVAL, entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)))
    selected_sensor_keys = get_selected_sensor_keys(
        entry.options.get(CONF_SELECTED_SENSORS, entry.data.get(CONF_SELECTED_SENSORS))
    )
    selected_descriptions = get_selected_sensor_descriptions(selected_sensor_keys)

    await _async_remove_deselected_sensor_entities(hass, entry, selected_sensor_keys)

    client = ModbusTcpClient(host=host, port=port, unit_id=unit_id, timeout=timeout)

    try:
        await client.async_check_socket()
    except ModbusTransportError as err:
        raise ConfigEntryNotReady(f"FF LE-03MW {entry.title}: brak połączenia TCP z bramką ({err})") from err

    coordinator = LE03MWCoordinator(
        hass=hass,
        client=client,
        sensor_descriptions=selected_descriptions,
        scan_interval_s=scan_interval,
    )

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = FFRuntimeData(
        client=client,
        coordinator=coordinator,
        selected_sensor_keys=selected_sensor_keys,
    )
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    _LOGGER.info(
        "FF LE-03MW: loaded entry '%s' (%s:%s, unit_id=%s, sensors=%s, scan=%ss)",
        entry.title,
        host,
        port,
        unit_id,
        len(selected_sensor_keys),
        scan_interval,
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: FFConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    runtime = getattr(entry, "runtime_data", None)
    if runtime is not None:
        await runtime.client.async_close()
    return unload_ok
