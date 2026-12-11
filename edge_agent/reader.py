"""Read-only Modbus access and decoding.

ReadOnlyModbus wraps a pymodbus client and exposes only the two read calls.
There is no write path in this package: that is the pilot-home safety rule.
"""

from __future__ import annotations

import struct
from typing import Protocol

from edge_agent.registers import REGISTERS_PER_TYPE, Field, RegisterMap


class RegisterSource(Protocol):
    def read(self, table: str, address: int, count: int) -> list[int]: ...


def decode(words: list[int], dtype: str) -> float:
    if dtype == "u16":
        return float(words[0])
    if dtype == "i16":
        return float(struct.unpack(">h", struct.pack(">H", words[0]))[0])
    raw = struct.pack(">HH", words[0], words[1])
    if dtype == "u32":
        return float(struct.unpack(">I", raw)[0])
    if dtype == "i32":
        return float(struct.unpack(">i", raw)[0])
    if dtype == "f32":
        return float(struct.unpack(">f", raw)[0])
    raise ValueError(f"Unknown data type {dtype!r}")


def read_map(source: RegisterSource, regmap: RegisterMap) -> dict[str, float]:
    out: dict[str, float] = {}
    for name, field in regmap.fields.items():
        out[name] = read_field(source, field)
    return out


def read_field(source: RegisterSource, field: Field) -> float:
    words = source.read(field.table, field.address, REGISTERS_PER_TYPE[field.dtype])
    return round(decode(words, field.dtype) * field.scale, 4)


class ModbusError(RuntimeError):
    pass


class ReadOnlyModbus:
    """Modbus RTU (RS485) or TCP client limited to function codes 3 and 4."""

    def __init__(self, *, port: str | None = None, host: str | None = None, tcp_port: int = 502,
                 baudrate: int = 9600, unit_id: int = 1, timeout: float = 2.0):
        from pymodbus.client import ModbusSerialClient, ModbusTcpClient

        if host:
            self._client = ModbusTcpClient(host, port=tcp_port, timeout=timeout)
        elif port:
            self._client = ModbusSerialClient(port, baudrate=baudrate, timeout=timeout)
        else:
            raise ValueError("Give a serial port (RS485) or a host (TCP)")
        self._unit = unit_id

    def read(self, table: str, address: int, count: int) -> list[int]:
        if not self._client.connected and not self._client.connect():
            raise ModbusError("Cannot open the Modbus connection")
        if table == "holding":
            fn = self._client.read_holding_registers
        elif table == "input":
            fn = self._client.read_input_registers
        else:
            raise ValueError(f"Unknown table {table!r}")
        try:
            result = fn(address, count=count, device_id=self._unit)
        except TypeError:  # pymodbus < 3.9 names it slave
            result = fn(address, count=count, slave=self._unit)
        if result.isError():
            raise ModbusError(f"Read of {table} {address} failed: {result}")
        return list(result.registers)

    def close(self) -> None:
        self._client.close()
