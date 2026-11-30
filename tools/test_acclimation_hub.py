"""Hub behaviour of the acclimation ramp, with Home Assistant stubbed out.

Checks that the ramp re-saves the Studio day program at the right level,
writes each day once, waits while the lamp is offline or a scene runs, and
never leaves a lamp dimmed after it is stopped.
"""
import asyncio
import importlib.util
import sys
import types
from datetime import date, datetime, timezone
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components/aipai_light"


def _stub(name: str, **attrs) -> types.ModuleType:
    module = types.ModuleType(name)
    module.__dict__.update(attrs)
    sys.modules[name] = module
    return module


_stub("homeassistant")
_stub("homeassistant.core", HomeAssistant=object, callback=lambda fn: fn)
_stub("homeassistant.helpers")
_stub("homeassistant.helpers.device_registry")
_stub("homeassistant.helpers.entity", DeviceInfo=dict)
_stub("homeassistant.helpers.event",
      async_track_point_in_time=lambda *a, **k: (lambda: None),
      async_track_time_change=lambda *a, **k: (lambda: None),
      async_track_time_interval=lambda *a, **k: (lambda: None),
      async_call_later=lambda *a, **k: (lambda: None))
_stub("homeassistant.util")
_stub("homeassistant.util.dt",
      utcnow=lambda: datetime.now(timezone.utc), now=lambda: datetime.now(timezone.utc))
sys.modules["homeassistant.util"].dt = sys.modules["homeassistant.util.dt"]


class _Mqtt:
    def __init__(self, *args, **kwargs):
        pass


package = _stub("aipai_light", __path__=[str(PKG)])
_stub("aipai_light.mqtt_client", AipaiMqttClient=_Mqtt)


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"aipai_light.{name}", PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


for _name in ("const", "protocol", "schedule", "acclimation"):
    _load(_name)
hub_module = _load("hub")

START = date(2026, 11, 30)


class FakeHass:
    def __init__(self):
        self.tasks = []

    def async_create_task(self, coro):
        self.tasks.append(asyncio.ensure_future(coro))


class FakeStore:
    def __init__(self):
        self.acclim = {}

    async def async_set_acclim(self, serial, cfg):
        self.acclim[serial] = dict(cfg)

    async def async_clear_acclim(self, serial):
        self.acclim.pop(serial, None)


class FakeStudio:
    def __init__(self, hub):
        self.hub = hub
        self.lock = asyncio.Lock()
        self.startup_hold = False
        self.data = {"program": "day", "program_execution": "device", "scene": None, "preview": None}
        self.deployed = []

    def owns_output(self):
        return bool(self.data["scene"] or self.data["preview"])

    async def deploy_program(self, item_id):
        assert self.lock.locked()
        self.deployed.append(self.hub.acclimation_percent())


class Hub(hub_module.AipaiLightHub):
    online = True

    @property
    def available(self):
        return self.online


class AcclimationHubTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.hub = Hub(FakeHass(), "A8SE1")
        self.hub.has_state = True
        self.today = START
        self.hub._today = lambda: self.today
        self.store = FakeStore()
        self.hub._night_store = self.store
        self.studio = FakeStudio(self.hub)
        self.hub.studio = self.studio

    async def day(self, n):
        self.today = date.fromordinal(START.toordinal() + n)
        await self.hub.async_apply_acclimation()

    async def test_device_program_ramps_daily_and_ends_at_100(self):
        await self.hub.async_start_acclimation(20, 14)
        self.assertEqual(self.studio.deployed, [80])
        await self.hub.async_apply_acclimation()
        self.assertEqual(self.studio.deployed, [80], "same day: no second write")
        await self.day(7)
        self.assertEqual(self.studio.deployed[-1], 90)
        self.assertEqual(self.store.acclim["A8SE1"]["applied_pct"], 90)
        await self.day(14)
        self.assertEqual(self.studio.deployed[-1], 100)
        self.assertIsNone(self.hub.acclim)
        self.assertEqual(self.store.acclim, {})

    async def test_waits_while_offline_or_scene(self):
        self.hub.online = False
        await self.hub.async_start_acclimation(20, 14)
        self.assertEqual(self.studio.deployed, [])
        self.assertTrue(self.hub.acclimation_snapshot()["pending"])
        self.hub.online = True
        self.studio.data["scene"] = {"id": "photo"}
        await self.hub.async_apply_acclimation()
        self.assertEqual(self.studio.deployed, [])
        self.studio.data["scene"] = None
        await self.hub.async_apply_acclimation()
        self.assertEqual(self.studio.deployed, [80])
        self.assertFalse(self.hub.acclimation_snapshot()["pending"])

    async def test_stop_offline_restores_100_later(self):
        await self.hub.async_start_acclimation(20, 14)
        self.hub.online = False
        await self.hub.async_stop_acclimation()
        self.assertFalse(self.hub.is_acclimating)
        self.assertEqual(self.hub.acclimation_percent(), 100)
        self.assertTrue(self.store.acclim["A8SE1"]["cancelled"], "survives a restart")
        self.hub.online = True
        await self.hub.async_apply_acclimation()
        self.assertEqual(self.studio.deployed, [80, 100])
        self.assertIsNone(self.hub.acclim)

    async def test_stop_before_first_write_needs_no_write(self):
        self.hub.online = False
        await self.hub.async_start_acclimation(20, 14)
        await self.hub.async_stop_acclimation()
        self.assertIsNone(self.hub.acclim)
        self.assertEqual(self.studio.deployed, [])

    async def test_restart_catches_up(self):
        await self.hub.async_restore_acclimation(
            {"started": "2026-11-30", "start_pct": 80, "days": 14, "applied_pct": 80})
        await self.day(2)
        self.assertEqual(self.studio.deployed, [83])


if __name__ == "__main__":
    unittest.main()
