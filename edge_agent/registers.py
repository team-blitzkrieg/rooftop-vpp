"""Register maps: which Modbus registers hold which value, per device model.

Each field: (register address, table, data type, scale to kW or V).
  table  "holding" = function code 3, "input" = function code 4 (both are reads).
  type   u16, i16, u32, i32 (big-endian word order) or f32 (IEEE float, big-endian).
  value  = raw * scale

Add a brand by copying a map and checking every address against the maker's
Modbus manual. Maps marked verified=False must be checked on a real unit before a pilot.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    address: int
    table: str  # "holding" or "input"
    dtype: str  # u16 | i16 | u32 | i32 | f32
    scale: float = 1.0


@dataclass(frozen=True)
class RegisterMap:
    name: str
    role: str  # "inverter" or "meter"
    fields: dict[str, Field]
    verified: bool
    source: str


REGISTERS_PER_TYPE = {"u16": 1, "i16": 1, "u32": 2, "i32": 2, "f32": 2}

MAPS: dict[str, RegisterMap] = {
    # Eastron SDM120-Modbus single-phase meter (Tier 2). Input registers, float32.
    # Active power is positive when the home imports from the grid.
    "sdm120": RegisterMap(
        name="sdm120",
        role="meter",
        fields={
            "voltage_v": Field(0x0000, "input", "f32"),
            "grid_power_kw": Field(0x000C, "input", "f32", 0.001),
            "import_kwh": Field(0x0048, "input", "f32"),
            "export_kwh": Field(0x004A, "input", "f32"),
        },
        verified=True,
        source="Eastron SDM120-Modbus protocol sheet",
    ),
    # Huawei SUN2000 over the SDongle / RS485. Holding registers.
    "huawei_sun2000": RegisterMap(
        name="huawei_sun2000",
        role="inverter",
        fields={
            "pv_input_kw": Field(32064, "holding", "i32", 0.001),
            "pv_kw": Field(32080, "holding", "i32", 0.001),
            "voltage_v": Field(32069, "holding", "u16", 0.1),
        },
        verified=False,
        source="Huawei SUN2000 Modbus interface definitions; check on the pilot unit",
    ),
    # Simulated inverter used by tests and by --simulate. Holding registers.
    "sim": RegisterMap(
        name="sim",
        role="inverter",
        fields={
            "pv_kw": Field(0, "holding", "u32", 0.001),
            "voltage_v": Field(2, "holding", "u16", 0.1),
        },
        verified=True,
        source="edge_agent.sim",
    ),
}


def get_map(name: str) -> RegisterMap:
    try:
        return MAPS[name]
    except KeyError as exc:
        raise ValueError(f"Unknown register map {name!r}. Known: {', '.join(sorted(MAPS))}") from exc
