"""Edge Unit agent tests. Simulated devices, in-memory API, no hardware, no network."""

from __future__ import annotations

import inspect
import json
import struct
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

import edge_agent.reader as reader_mod
from edge_agent.agent import COLOMBO, Agent, to_reading
from edge_agent.buffer import Buffer
from edge_agent.reader import decode, read_map
from edge_agent.registers import MAPS
from edge_agent.sim import SimulatedDevice
from api.app import create_app
from api.memory import MemoryStore

NOON = datetime(2026, 12, 11, 12, 0, tzinfo=COLOMBO)


class Clock:
    def __init__(self, t):
        self.t = t

    def __call__(self):
        return self.t


def _api():
    store = MemoryStore()
    store.add_site("home-a")
    store.add_device("edge-1", "home-a", "key-1")
    client = TestClient(create_app(store))

    class Net:
        up = True
        calls = 0

        def __call__(self, url, headers, body):
            self.calls += 1
            if not self.up:
                raise ConnectionError("no internet")
            return client.post("/ingest", headers=headers, json=body).status_code

    return store, Net()


def _agent(tmp_path, net, clock, meter=True, inverter=True):
    return Agent(
        buffer=Buffer(tmp_path / "q.sqlite"),
        api_url="http://api",
        device_key="key-1",
        inverter=(SimulatedDevice("sim", clock=clock), MAPS["sim"]) if inverter else None,
        meter=(SimulatedDevice("sdm120", clock=clock), MAPS["sdm120"]) if meter else None,
        poster=net,
        health_path=tmp_path / "health.json",
        clock=clock,
    )


def test_decode_types():
    assert decode([0xFFFF], "i16") == -1
    assert decode([0x0001, 0x0000], "u32") == 65536
    assert decode([0xFFFF, 0xFFFE], "i32") == -2
    hi, lo = struct.unpack(">HH", struct.pack(">f", 231.5))
    assert decode([hi, lo], "f32") == pytest.approx(231.5)


def test_simulated_devices_read_back_through_register_maps():
    clock = Clock(NOON)
    inv = read_map(SimulatedDevice("sim", clock=clock), MAPS["sim"])
    met = read_map(SimulatedDevice("sdm120", clock=clock), MAPS["sdm120"])
    assert inv["pv_kw"] == pytest.approx(5.0)
    assert inv["voltage_v"] == pytest.approx(231.0)
    assert met["grid_power_kw"] == pytest.approx(-4.2)  # exporting at noon
    assert met["voltage_v"] == pytest.approx(231.0)


def test_reading_maps_meter_sign_to_import_and_export():
    r = to_reading(NOON, {"pv_kw": 5.0}, {"grid_power_kw": -4.2})
    assert r["export_kw"] == 4.2 and r["import_kw"] == 0.0
    assert r["consumption_kw"] == pytest.approx(0.8)
    night = to_reading(NOON, {"pv_kw": 0.0}, {"grid_power_kw": 0.8})
    assert night["import_kw"] == 0.8 and night["export_kw"] == 0.0
    assert to_reading(NOON, None, None) is None


def test_tick_uploads_to_the_real_ingest_endpoint(tmp_path):
    store, net = _api()
    agent = _agent(tmp_path, net, Clock(NOON))
    agent.tick()
    assert store.reading_count("home-a") == 1
    assert agent.buffer.size() == 0
    health = json.loads((tmp_path / "health.json").read_text())
    assert health["uploaded"] == 1 and health["controls_equipment"] is False


def test_offline_readings_are_kept_and_sent_in_order_later(tmp_path):
    store, net = _api()
    clock = Clock(NOON)
    agent = _agent(tmp_path, net, clock)
    net.up = False
    for _ in range(30):
        agent.tick()
        clock.t += timedelta(minutes=1)
    assert agent.buffer.size() == 30
    assert store.reading_count("home-a") == 0
    net.up = True
    agent.tick()
    assert store.reading_count("home-a") == 31
    assert agent.buffer.size() == 0


def test_queue_survives_a_restart(tmp_path):
    _, net = _api()
    net.up = False
    clock = Clock(NOON)
    _agent(tmp_path, net, clock).tick()
    again = _agent(tmp_path, net, clock)
    assert again.buffer.size() == 1


def test_readings_older_than_7_days_are_dropped(tmp_path):
    _, net = _api()
    net.up = False
    clock = Clock(NOON)
    agent = _agent(tmp_path, net, clock)
    agent.tick()
    clock.t += timedelta(days=8)
    agent.tick()
    assert agent.buffer.size() == 1
    assert agent.health.dropped_old == 1


def test_bad_key_keeps_readings_queued(tmp_path):
    store, net = _api()
    agent = _agent(tmp_path, net, Clock(NOON))
    agent.headers = {"X-Device-Key": "wrong"}
    agent.tick()
    assert agent.buffer.size() == 1
    assert "401" in agent.health.last_error
    assert store.reading_count() == 0


def test_one_device_failing_does_not_stop_the_other(tmp_path):
    store, net = _api()
    clock = Clock(NOON)
    agent = _agent(tmp_path, net, clock)
    agent.inverter[0].fail = True
    agent.tick()
    assert agent.health.read_failures == 1
    assert store.reading_count("home-a") == 1  # meter-only reading still sent


def test_agent_has_no_write_path():
    src = inspect.getsource(reader_mod)
    assert "write_register" not in src and "write_coil" not in src
    for dev in (SimulatedDevice("sim"), SimulatedDevice("sdm120")):
        assert dev.writes == 0


def test_unverified_map_is_refused_without_opt_in():
    from edge_agent.__main__ import build

    cfg = {"api_url": "http://api", "device_key": "k", "inverter": {"map": "huawei_sun2000"},
           "buffer_path": ":memory:"}
    with pytest.raises(SystemExit):
        build(cfg, simulate=True)
