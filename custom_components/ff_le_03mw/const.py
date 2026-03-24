from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
import re
import unicodedata

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import CONF_HOST, CONF_PORT

DOMAIN = "ff_le_03mw"
PLATFORMS = ["sensor"]

CONF_NAME = "name"
CONF_UNIT_ID = "unit_id"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_TIMEOUT = "timeout"
CONF_SELECTED_SENSORS = "selected_sensors"

DEFAULT_PORT = 4196
DEFAULT_UNIT_ID = 5
DEFAULT_SCAN_INTERVAL = 15
DEFAULT_TIMEOUT = 3.0
DEFAULT_NAME = "F&F LE-03MW"

MIN_SCAN_INTERVAL = 5
MAX_SCAN_INTERVAL = 300
MIN_TIMEOUT = 1.0
MAX_TIMEOUT = 15.0

UPDATE_INTERVAL = timedelta(seconds=DEFAULT_SCAN_INTERVAL)


def _slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = value.encode("ascii", "ignore").decode("ascii")
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "_", value).strip("_")
    return value


@dataclass(frozen=True, slots=True)
class FFSensorDescription:
    key: str
    name: str
    address: int
    unit: str | None = None
    device_class: SensorDeviceClass | None = None
    input_type: str = "input"
    dtype: str = "float32"
    scale: float = 1.0
    precision: int | None = None
    word_swap: bool = False
    fallback: bool = True


_RAW_SENSOR_DEFS = [
    {"name": "Napięcie L1", "address": 14, "unit": "V", "device_class": SensorDeviceClass.VOLTAGE, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Napięcie L2", "address": 16, "unit": "V", "device_class": SensorDeviceClass.VOLTAGE, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Napięcie L3", "address": 18, "unit": "V", "device_class": SensorDeviceClass.VOLTAGE, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Częstotliwość", "address": 20, "unit": "Hz", "device_class": SensorDeviceClass.FREQUENCY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Prąd L1", "address": 22, "unit": "A", "device_class": SensorDeviceClass.CURRENT, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Prąd L2", "address": 24, "unit": "A", "device_class": SensorDeviceClass.CURRENT, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Prąd L3", "address": 26, "unit": "A", "device_class": SensorDeviceClass.CURRENT, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc czynna", "address": 28, "unit": "kW", "device_class": SensorDeviceClass.POWER, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc czynna L1", "address": 30, "unit": "kW", "device_class": SensorDeviceClass.POWER, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc czynna L2", "address": 32, "unit": "kW", "device_class": SensorDeviceClass.POWER, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc czynna L3", "address": 34, "unit": "kW", "device_class": SensorDeviceClass.POWER, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc bierna", "address": 36, "unit": "kvar", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc bierna L1", "address": 38, "unit": "kvar", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc bierna L2", "address": 40, "unit": "kvar", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc bierna L3", "address": 42, "unit": "kvar", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc pozorna", "address": 44, "unit": "kVA", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc pozorna L1", "address": 46, "unit": "kVA", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc pozorna L2", "address": 48, "unit": "kVA", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Moc pozorna L3", "address": 50, "unit": "kVA", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Współczynnik mocy", "address": 52, "unit": None, "device_class": None, "input_type": "input", "dtype": "float32", "precision": 2},
    {"name": "Współczynnik mocy L1", "address": 54, "unit": None, "device_class": None, "input_type": "input", "dtype": "float32", "precision": 2},
    {"name": "Współczynnik mocy L2", "address": 56, "unit": None, "device_class": None, "input_type": "input", "dtype": "float32", "precision": 2},
    {"name": "Współczynnik mocy L3", "address": 58, "unit": None, "device_class": None, "input_type": "input", "dtype": "float32", "precision": 2},
    {"name": "Energia czynna całkowita", "address": 256, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna L1", "address": 258, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna L2", "address": 260, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna L3", "address": 262, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna pobrana", "address": 264, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna pobrana L1", "address": 266, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna pobrana L2", "address": 268, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna pobrana L3", "address": 270, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna oddana", "address": 272, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna oddana L1", "address": 274, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna oddana L2", "address": 276, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia czynna oddana L3", "address": 278, "unit": "kWh", "device_class": SensorDeviceClass.ENERGY, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna całkowita", "address": 280, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna L1", "address": 282, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna L2", "address": 284, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna L3", "address": 286, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna pobrana", "address": 288, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna pobrana L1", "address": 290, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna pobrana L2", "address": 292, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna pobrana L3", "address": 294, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna oddana", "address": 296, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna oddana L1", "address": 298, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna oddana L2", "address": 300, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
    {"name": "Energia bierna oddana L3", "address": 302, "unit": "kVArh", "device_class": None, "input_type": "input", "dtype": "float32", "precision": 1},
]

SENSOR_DESCRIPTIONS = tuple(
    FFSensorDescription(
        key=f"{_slugify(item['name'])}_{item['address']}",
        name=item['name'],
        address=item['address'],
        unit=item.get('unit'),
        device_class=item.get('device_class'),
        input_type=item.get('input_type', 'input'),
        dtype=item.get('dtype', 'uint16'),
        scale=float(item.get('scale', 1.0)),
        precision=item.get('precision'),
        word_swap=bool(item.get('word_swap', False)),
        fallback=bool(item.get('fallback', True)),
    )
    for item in _RAW_SENSOR_DEFS
)

SENSOR_BY_KEY = {sensor.key: sensor for sensor in SENSOR_DESCRIPTIONS}
SENSOR_KEYS = tuple(sensor.key for sensor in SENSOR_DESCRIPTIONS)
SENSOR_OPTIONS = {sensor.key: sensor.name for sensor in SENSOR_DESCRIPTIONS}


def normalize_selected_sensor_keys(selected: list[str] | tuple[str, ...] | None) -> tuple[str, ...]:
    if not selected:
        return SENSOR_KEYS
    normalized = []
    for key in selected:
        if key in SENSOR_BY_KEY and key not in normalized:
            normalized.append(key)
    return tuple(normalized) or SENSOR_KEYS


def get_sensor_options() -> dict[str, str]:
    return SENSOR_OPTIONS


def get_selected_sensor_keys(selected: list[str] | tuple[str, ...] | None) -> tuple[str, ...]:
    return normalize_selected_sensor_keys(selected)


def get_selected_sensor_descriptions(selected_keys: list[str] | tuple[str, ...] | None) -> tuple[FFSensorDescription, ...]:
    selected = set(normalize_selected_sensor_keys(selected_keys))
    return tuple(sensor for sensor in SENSOR_DESCRIPTIONS if sensor.key in selected)
