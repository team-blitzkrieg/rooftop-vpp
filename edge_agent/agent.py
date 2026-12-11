"""The agent loop: read, queue, upload, report health."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

from edge_agent import __version__
from edge_agent.buffer import Buffer
from edge_agent.reader import RegisterSource, read_map
from edge_agent.registers import RegisterMap

COLOMBO = timezone(timedelta(hours=5, minutes=30))

# post(url, headers, json) -> HTTP status code. Raises on network failure.
Poster = Callable[[str, dict, dict], int]


def requests_poster(timeout: float = 10.0) -> Poster:
    import requests

    def post(url: str, headers: dict, body: dict) -> int:
        return requests.post(url, headers=headers, json=body, timeout=timeout).status_code

    return post


def to_reading(ts: datetime, inverter: dict | None, meter: dict | None) -> dict | None:
    """Turn raw device values into the API's ReadingIn body. None if nothing was read."""
    body: dict = {"timestamp": ts.isoformat(timespec="seconds")}
    pv = inverter.get("pv_kw") if inverter else None
    if pv is not None:
        body["pv_kw"] = max(pv, 0.0)
    if meter and meter.get("grid_power_kw") is not None:
        grid = meter["grid_power_kw"]
        body["import_kw"] = round(max(grid, 0.0), 4)
        body["export_kw"] = round(max(-grid, 0.0), 4)
        if pv is not None:
            body["consumption_kw"] = round(max(pv + grid, 0.0), 4)
    return body if len(body) > 1 else None


@dataclass
class Health:
    started_at: str
    version: str = __version__
    last_read_at: str | None = None
    last_upload_at: str | None = None
    last_error: str | None = None
    read_failures: int = 0
    upload_failures: int = 0
    uploaded: int = 0
    rejected: int = 0
    queue_size: int = 0
    dropped_old: int = 0
    controls_equipment: bool = False
    extra: dict = field(default_factory=dict)


class Agent:
    def __init__(self, *, buffer: Buffer, api_url: str, device_key: str,
                 inverter: tuple[RegisterSource, RegisterMap] | None = None,
                 meter: tuple[RegisterSource, RegisterMap] | None = None,
                 poster: Poster | None = None, health_path: str | Path | None = None,
                 clock: Callable[[], datetime] | None = None, batch: int = 100):
        if inverter is None and meter is None:
            raise ValueError("Configure an inverter, a meter, or both")
        self.buffer = buffer
        self.url = api_url.rstrip("/") + "/ingest"
        self.headers = {"X-Device-Key": device_key}
        self.inverter = inverter
        self.meter = meter
        self.poster = poster or requests_poster()
        self.health_path = Path(health_path) if health_path else None
        self.clock = clock or (lambda: datetime.now(COLOMBO))
        self.batch = batch
        self.health = Health(started_at=self.clock().isoformat(timespec="seconds"))

    # one minute of work
    def tick(self) -> None:
        self.read_once()
        self.health.dropped_old += self.buffer.prune(self.clock())
        self.upload()
        self.health.queue_size = self.buffer.size()
        self.write_health()

    def read_once(self) -> dict | None:
        now = self.clock().replace(second=0, microsecond=0)
        values = {}
        for role, dev in (("inverter", self.inverter), ("meter", self.meter)):
            if dev is None:
                continue
            try:
                values[role] = read_map(*dev)
            except Exception as exc:  # one device down must not stop the other
                self.health.read_failures += 1
                self.health.last_error = f"{role}: {exc}"
        reading = to_reading(now, values.get("inverter"), values.get("meter"))
        if reading:
            self.buffer.put(reading)
            self.health.last_read_at = reading["timestamp"]
            if "voltage_v" in values.get("meter", values.get("inverter", {})):
                self.health.extra["voltage_v"] = values.get("meter", values.get("inverter"))["voltage_v"]
        return reading

    def upload(self) -> int:
        sent = 0
        for row_id, body in self.buffer.oldest(self.batch):
            try:
                status = self.poster(self.url, self.headers, body)
            except Exception as exc:  # offline: keep everything, try next minute
                self.health.upload_failures += 1
                self.health.last_error = f"upload: {exc}"
                self.buffer.failed(row_id)
                break
            if status == 200:
                self.buffer.done(row_id)
                sent += 1
            elif status in (400, 422):  # the server will never accept it: drop it
                self.buffer.done(row_id)
                self.health.rejected += 1
            else:  # 401, 5xx: keep and retry later
                self.health.upload_failures += 1
                self.health.last_error = f"upload: HTTP {status}"
                self.buffer.failed(row_id)
                break
        if sent:
            self.health.uploaded += sent
            self.health.last_upload_at = self.clock().isoformat(timespec="seconds")
        return sent

    def write_health(self) -> None:
        if not self.health_path:
            return
        self.health_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.health_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.health.__dict__, indent=1), encoding="utf-8")
        tmp.replace(self.health_path)

    def run(self, interval_s: float = 60.0, stop: Callable[[], bool] = lambda: False) -> None:
        while not stop():
            started = time.monotonic()
            self.tick()
            time.sleep(max(0.0, interval_s - (time.monotonic() - started)))
