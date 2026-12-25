# Edge Unit

Owner: Tatiana Armstrong (mechatronics) and Mithil Rajapakse (electrical engineering).

## Purpose

The box in the house. A Raspberry Pi reads the solar inverter, the battery and the EV charger over RS485/Modbus, and writes back the action the scheduler has chosen: use, store, shift or hold.

## Planned contents

- A Modbus client, and a short register map for each device we actually have on the pilot
- A separate adapter for the inverter, the battery and the EV charger, so a second brand does not force a rewrite of the scheduler
- A loop that reads measurements every few minutes and applies the latest command
- Local configuration for the pilot home: serial port, device address, model
- Wiring notes for the Pi and the RS485 adaptor

No device code has been written yet.

## Software on the unit: `edge_agent/` (11 Dec 2026)

Python service for the Pi. Read-only: the Modbus wrapper has only function codes 3 and 4.

| Does | How |
|---|---|
| Reads inverter and meter every minute | `reader.py`, register maps in `registers.py` (SDM120 verified; Huawei SUN2000 not yet checked on a unit, so it is refused unless `allow_unverified_map = true`) |
| Keeps readings when offline | SQLite queue, 7 days, survives reboots (`buffer.py`) |
| Uploads | `POST /ingest` with `X-Device-Key`, oldest first; 401/5xx keep the reading, 422 drops it |
| Health | `/var/lib/edge-agent/health.json`: last read, last upload, failures, queue size, version |
| Runs on the Pi | `deploy/edge-agent.service` (systemd) and `deploy/edge-agent.toml.example` |

Try it on a laptop: `python -m edge_agent --simulate --api http://localhost:8000 --key <device key> --once`. Tests: `pytest tests/test_edge_agent.py` (11 tests, simulated inverter and meter, real API in memory).

Not yet: a real inverter read, over-the-air updates, QR provisioning, and a health endpoint on the server (health is only a local file for now).
