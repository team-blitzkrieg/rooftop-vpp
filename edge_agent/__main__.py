"""Run the Edge Unit agent.

  python -m edge_agent --config /etc/edge-agent.toml          # on the Pi
  python -m edge_agent --simulate --api http://localhost:8000 --key KEY --once
"""

from __future__ import annotations

import argparse
import os
import sys
import tomllib

from edge_agent.agent import Agent
from edge_agent.buffer import Buffer
from edge_agent.reader import ReadOnlyModbus
from edge_agent.registers import get_map
from edge_agent.sim import SimulatedDevice


def build(cfg: dict, simulate: bool) -> Agent:
    def device(section: str):
        dev = cfg.get(section)
        if not dev:
            return None
        regmap = get_map(dev["map"])
        if not regmap.verified and not dev.get("allow_unverified_map", False):
            sys.exit(f"[{section}] map {regmap.name} is not verified on a real unit. "
                     "Check the addresses, then set allow_unverified_map = true.")
        if simulate:
            return SimulatedDevice("sdm120" if regmap.role == "meter" else "sim"), regmap
        return ReadOnlyModbus(port=dev.get("serial_port"), host=dev.get("host"),
                              tcp_port=dev.get("tcp_port", 502), baudrate=dev.get("baudrate", 9600),
                              unit_id=dev.get("unit_id", 1)), regmap

    key = cfg.get("device_key") or os.environ.get("EDGE_DEVICE_KEY", "")
    if not key:
        sys.exit("No device key: set device_key in the config or EDGE_DEVICE_KEY")
    return Agent(
        buffer=Buffer(cfg.get("buffer_path", "/var/lib/edge-agent/queue.sqlite")),
        api_url=cfg["api_url"],
        device_key=key,
        inverter=device("inverter"),
        meter=device("meter"),
        health_path=cfg.get("health_path", "/var/lib/edge-agent/health.json"),
    )


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="edge_agent")
    p.add_argument("--config", help="TOML config file")
    p.add_argument("--simulate", action="store_true", help="use simulated devices instead of Modbus")
    p.add_argument("--api", help="API base URL (overrides config)")
    p.add_argument("--key", help="device key (overrides config)")
    p.add_argument("--once", action="store_true", help="run one cycle and exit")
    p.add_argument("--interval", type=float, default=60.0)
    a = p.parse_args(argv)

    cfg: dict = {}
    if a.config:
        with open(a.config, "rb") as fh:
            cfg = tomllib.load(fh)
    if a.simulate and not a.config:
        cfg = {"inverter": {"map": "sim"}, "meter": {"map": "sdm120"},
               "buffer_path": "edge-agent-data/queue.sqlite", "health_path": "edge-agent-data/health.json"}
    if a.api:
        cfg["api_url"] = a.api
    if a.key:
        cfg["device_key"] = a.key
    if "api_url" not in cfg:
        sys.exit("No API URL: set api_url in the config or pass --api")

    agent = build(cfg, a.simulate)
    if a.once:
        agent.tick()
        print(agent.health.__dict__)
    else:
        agent.run(a.interval)


if __name__ == "__main__":
    main()
