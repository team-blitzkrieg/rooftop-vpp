"""Simulated inverter and meter, for tests and bench runs without hardware."""

from __future__ import annotations

import math
import struct
from datetime import datetime

from edge_agent.registers import MAPS


class SimulatedDevice:
    """Answers reads like a 5 kW inverter (map "sim") or an SDM120 meter (map "sdm120").

    Power follows a clear-sky bell from 06:00 to 18:00 local time; the meter
    shows a 0.8 kW house load minus the solar output (negative = export).
    """

    def __init__(self, kind: str = "sim", clock=datetime.now, size_kw: float = 5.0,
                 load_kw: float = 0.8, fail: bool = False):
        self.kind = kind
        self.clock = clock
        self.size_kw = size_kw
        self.load_kw = load_kw
        self.fail = fail
        self.writes = 0  # stays 0: the agent has no write path

    def pv_kw(self) -> float:
        t = self.clock()
        hour = t.hour + t.minute / 60
        if not 6 <= hour <= 18:
            return 0.0
        return round(self.size_kw * math.sin(math.pi * (hour - 6) / 12) ** 2, 3)

    def read(self, table: str, address: int, count: int) -> list[int]:
        if self.fail:
            from edge_agent.reader import ModbusError

            raise ModbusError("simulated timeout")
        regs = self._registers()
        return [regs[(table, address + i)] for i in range(count)]

    def _registers(self) -> dict[tuple[str, int], int]:
        regs: dict[tuple[str, int], int] = {}
        if self.kind == "sim":
            watts = int(self.pv_kw() * 1000)
            regs[("holding", 0)], regs[("holding", 1)] = watts >> 16, watts & 0xFFFF
            regs[("holding", 2)] = 2310
        elif self.kind == "sdm120":
            grid_w = (self.load_kw - self.pv_kw()) * 1000
            for name, value in {"voltage_v": 231.0, "grid_power_kw": grid_w,
                                "import_kwh": 1234.5, "export_kwh": 567.8}.items():
                addr = MAPS["sdm120"].fields[name].address
                hi, lo = struct.unpack(">HH", struct.pack(">f", value))
                regs[("input", addr)], regs[("input", addr + 1)] = hi, lo
        else:
            raise ValueError(self.kind)
        return regs
