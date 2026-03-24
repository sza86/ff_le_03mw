from __future__ import annotations

import logging
import struct
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, FFSensorDescription

_LOGGER = logging.getLogger(__name__)

# Bezpieczny limit dla pojedynczego odczytu Modbus.
# Standardowo urządzenia Modbus dopuszczają do 125 rejestrów,
# ale zostawiamy zapas.
MAX_BLOCK_REGISTERS = 120

# Maksymalna dopuszczalna przerwa między kolejnymi sensorami,
# aby nadal łączyć je do jednego bloku.
MAX_GAP_BETWEEN_SENSORS = 8


@dataclass(frozen=True, slots=True)
class _BlockPlan:
    """Plan jednego blokowego odczytu Modbus."""

    start: int
    count: int
    preferred_kind: str
    allow_fallback: bool
    sensors: tuple[FFSensorDescription, ...]

    @property
    def cache_key(self) -> str:
        return f"{self.preferred_kind}:{self.start}:{self.count}"


class LE03MWCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Koordynator odczytów Modbus dla LE-03MW z odczytem blokowym."""

    def __init__(
        self,
        hass: HomeAssistant,
        client,
        sensor_descriptions: tuple[FFSensorDescription, ...],
        scan_interval_s: int | None = None,
    ) -> None:
        interval = timedelta(seconds=scan_interval_s or DEFAULT_SCAN_INTERVAL)
        super().__init__(hass, _LOGGER, name="LE03MW Coordinator", update_interval=interval)
        self.client = client
        self.sensor_descriptions = sensor_descriptions

        # Gotowe plany odczytów blokowych budowane raz przy starcie.
        self._read_plans = self._build_read_plans(sensor_descriptions)

        # Cache skutecznego typu odczytu dla bloku.
        # Dzięki temu po pierwszym udanym fallbacku nie próbujemy
        # w kolejnych cyklach znowu błędnego typu rejestru.
        self._block_kind_cache: dict[str, str] = {}

        _LOGGER.debug(
            "FF LE-03MW: zbudowano %s planów odczytu blokowego",
            len(self._read_plans),
        )
        for plan in self._read_plans:
            _LOGGER.debug(
                "FF LE-03MW: blok start=%s count=%s kind=%s fallback=%s sensors=%s",
                plan.start,
                plan.count,
                plan.preferred_kind,
                plan.allow_fallback,
                len(plan.sensors),
            )

    async def _async_update_data(self) -> dict[str, Any]:
        results: dict[str, Any] = {}
        errors: list[str] = []

        for plan in self._read_plans:
            regs = await self._read_block(plan, errors)
            if not regs:
                continue

            block_end = plan.start + plan.count

            for sensor in plan.sensors:
                reg_count = self._register_count_for_dtype(sensor.dtype)
                start_idx = sensor.address - plan.start
                end_idx = start_idx + reg_count

                if start_idx < 0 or end_idx > len(regs):
                    errors.append(
                        f"{sensor.key} poza zakresem bloku {plan.start}-{block_end - 1}"
                    )
                    continue

                sensor_regs = regs[start_idx:end_idx]

                try:
                    value = self._decode_registers(sensor_regs, sensor.dtype, sensor.word_swap)
                except Exception as err:
                    errors.append(f"{sensor.key} decode: {err}")
                    continue

                if sensor.scale != 1.0:
                    value = value * sensor.scale
                if sensor.precision is not None and isinstance(value, (int, float)):
                    value = round(value, int(sensor.precision))

                # Zostawiam zgodność z dotychczasowym sposobem zapisu.
                results[sensor.key] = value
                results[sensor.name] = value
                results[str(sensor.address)] = value

        if not results and errors:
            raise UpdateFailed("FF LE-03MW: żadnego wybranego sensora nie udało się odczytać")

        if errors:
            _LOGGER.warning(
                "FF LE-03MW: %s problemów odczytu; pierwszy: %s",
                len(errors),
                errors[0],
            )

        return results

    async def _read_block(self, plan: _BlockPlan, errors: list[str]) -> list[int] | None:
        cached_kind = self._block_kind_cache.get(plan.cache_key)
        kinds_to_try: list[str] = []

        # Najpierw próbujemy to, co już wcześniej zadziałało.
        if cached_kind:
            kinds_to_try.append(cached_kind)

        # Potem preferowany typ z definicji.
        if plan.preferred_kind not in kinds_to_try:
            kinds_to_try.append(plan.preferred_kind)

        # Na końcu fallback dla całego bloku.
        if plan.allow_fallback:
            other = "input" if plan.preferred_kind == "holding" else "holding"
            if other not in kinds_to_try:
                kinds_to_try.append(other)

        read_errors: list[str] = []

        for kind in kinds_to_try:
            try:
                regs = await self._read_register_block(kind, plan.start, plan.count)
                self._block_kind_cache[plan.cache_key] = kind

                if kind != plan.preferred_kind:
                    _LOGGER.debug(
                        "FF LE-03MW: blok %s-%s odczytany przez fallback %s->%s",
                        plan.start,
                        plan.start + plan.count - 1,
                        plan.preferred_kind,
                        kind,
                    )

                return regs
            except Exception as err:
                read_errors.append(f"{kind}@{plan.start}/{plan.count}: {err}")

        errors.append(
            f"blok {plan.start}-{plan.start + plan.count - 1}: " + " / ".join(read_errors)
        )
        return None

    async def _read_register_block(self, kind: str, address: int, count: int) -> list[int]:
        if kind == "holding":
            return await self.client.async_read_holding_registers(address, count)
        return await self.client.async_read_input_registers(address, count)

    @staticmethod
    def _register_count_for_dtype(dtype: str) -> int:
        return 1 if dtype in ("uint16", "int16") else 2

    @classmethod
    def _build_read_plans(
        cls,
        sensor_descriptions: tuple[FFSensorDescription, ...],
    ) -> tuple[_BlockPlan, ...]:
        grouped: dict[str, list[FFSensorDescription]] = {}

        # Grupowanie po typie rejestru: input / holding
        for sensor in sensor_descriptions:
            grouped.setdefault(sensor.input_type, []).append(sensor)

        plans: list[_BlockPlan] = []

        for input_type, sensors in grouped.items():
            ordered = sorted(sensors, key=lambda item: item.address)

            current: list[FFSensorDescription] = []
            current_start: int | None = None
            current_end = 0

            for sensor in ordered:
                reg_count = cls._register_count_for_dtype(sensor.dtype)
                sensor_end = sensor.address + reg_count

                if not current:
                    current = [sensor]
                    current_start = sensor.address
                    current_end = sensor_end
                    continue

                assert current_start is not None

                gap = sensor.address - current_end
                new_span = sensor_end - current_start

                if gap <= MAX_GAP_BETWEEN_SENSORS and new_span <= MAX_BLOCK_REGISTERS:
                    current.append(sensor)
                    current_end = max(current_end, sensor_end)
                    continue

                plans.append(
                    _BlockPlan(
                        start=current_start,
                        count=current_end - current_start,
                        preferred_kind=input_type,
                        allow_fallback=all(item.fallback for item in current),
                        sensors=tuple(current),
                    )
                )

                current = [sensor]
                current_start = sensor.address
                current_end = sensor_end

            if current and current_start is not None:
                plans.append(
                    _BlockPlan(
                        start=current_start,
                        count=current_end - current_start,
                        preferred_kind=input_type,
                        allow_fallback=all(item.fallback for item in current),
                        sensors=tuple(current),
                    )
                )

        plans.sort(key=lambda item: item.start)
        return tuple(plans)

    @staticmethod
    def _decode_registers(regs: list[int], dtype: str, word_swap: bool) -> Any:
        if dtype == "uint16":
            return int(regs[0] & 0xFFFF)

        if dtype == "int16":
            val = regs[0]
            if val & 0x8000:
                val -= 0x10000
            return int(val)

        if dtype in ("uint32", "float32"):
            if len(regs) < 2:
                raise ValueError("brak dwóch rejestrów dla wartości 32-bit")
            hi, lo = regs[0], regs[1]
            if word_swap:
                hi, lo = lo, hi
            raw = (hi << 16) | lo
            if dtype == "uint32":
                return int(raw & 0xFFFFFFFF)
            return struct.unpack(">f", raw.to_bytes(4, "big"))[0]

        raise ValueError(f"Nieznany data_type: {dtype}")