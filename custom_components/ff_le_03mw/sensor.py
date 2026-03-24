from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import FFConfigEntry
from .const import CONF_NAME, DOMAIN, FFSensorDescription
from .coordinator import LE03MWCoordinator


async def async_setup_entry(hass, entry: FFConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data.coordinator
    async_add_entities(FFSensorEntity(entry, coordinator, description) for description in coordinator.sensor_descriptions)


class FFSensorEntity(CoordinatorEntity[LE03MWCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, entry: FFConfigEntry, coordinator: LE03MWCoordinator, description: FFSensorDescription) -> None:
        super().__init__(coordinator)
        self._description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_name = description.name
        self._attr_native_unit_of_measurement = description.unit
        self._attr_device_class = description.device_class
        if description.precision is not None:
            self._attr_suggested_display_precision = description.precision
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data.get(CONF_NAME, entry.title),
            manufacturer="F&F",
            model="LE-03MW",
        )

    @property
    def native_value(self) -> Any:
        data = self.coordinator.data or {}
        return data.get(self._description.key)
