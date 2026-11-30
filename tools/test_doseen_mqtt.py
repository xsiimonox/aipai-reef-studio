#!/usr/bin/env python3
"""Cloud MQTT transport without broker, Home Assistant or aquarium writes."""
import importlib.util
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock

from paho.mqtt.reasoncodes import ReasonCode
from paho.mqtt.packettypes import PacketTypes

ROOT = Path(__file__).resolve().parents[1]
PKG = "custom_components.aipai_light"
package = types.ModuleType(PKG)
package.__path__ = [str(ROOT / "custom_components/aipai_light")]
sys.modules.setdefault("custom_components", types.ModuleType("custom_components"))
sys.modules[PKG] = package


def load(name):
    spec = importlib.util.spec_from_file_location(f"{PKG}.{name}", ROOT / f"custom_components/aipai_light/{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


doseen = load("doseen_mqtt")
mqtt_client = load("mqtt_client")
gen2_client = load("gen2_client")
OK = ReasonCode(PacketTypes.CONNACK, "Success")
BAD = ReasonCode(PacketTypes.CONNACK, "Not authorized")


class SharedModuleTests(unittest.TestCase):
    def test_topics_and_unique_client_id(self):
        self.assertEqual(doseen.command_topic("light", "A1"), "light/A1/mob")
        self.assertEqual(doseen.device_topic("water", "W1"), "water/W1/dev")
        self.assertRegex(doseen.client_id("A8SE8-A1"), r"^A8SE8-A1-HA-[0-9a-f]{6}$")
        self.assertNotEqual(doseen.client_id("x"), doseen.client_id("x"))

    def test_decode_payload(self):
        self.assertEqual(doseen.decode_payload(b'{"a": 1}'), {"a": 1})
        self.assertIsNone(doseen.decode_payload(b"not json"))
        self.assertIsNone(doseen.decode_payload(b"[1, 2]"))

    def test_reason_codes(self):
        self.assertTrue(doseen.is_success(OK))
        self.assertFalse(doseen.is_success(BAD))
        self.assertTrue(doseen.is_success(0))
        self.assertFalse(doseen.is_success(5))

    def test_client_uses_callback_api_v2_over_websocket(self):
        client = doseen.create_client("id-1", websocket=True)
        self.assertEqual(client._callback_api_version, doseen.mqtt.CallbackAPIVersion.VERSION2)
        self.assertEqual(client._transport, "websockets")


class LightClientTests(unittest.TestCase):
    def make(self, cls):
        messages, states = [], []
        client = cls("A1", messages.append, states.append)
        return client, messages, states

    def test_connect_subscribes_and_reports(self):
        light, _, states = self.make(mqtt_client.AipaiMqttClient)
        paho = Mock()
        light._handle_connect(paho, None, {}, OK, None)
        paho.subscribe.assert_called_once_with("light/A1/dev")
        light._handle_connect(paho, None, {}, BAD, None)
        light._handle_disconnect(paho, None, {}, OK, None)
        self.assertEqual(states, [True, False, False])

    def test_messages_and_commands(self):
        light, messages, _ = self.make(mqtt_client.AipaiMqttClient)
        light._handle_message(None, None, types.SimpleNamespace(payload=b'{"type":"config"}'))
        light._handle_message(None, None, types.SimpleNamespace(payload=b"garbage"))
        self.assertEqual(messages, [{"type": "config"}])
        light._client = Mock()
        light.request_state()
        light._client.publish.assert_called_once_with("light/A1/mob", '{"type": "readconfig", "msg": "read=config"}')

    def test_gen2_client_callbacks(self):
        gen2, messages, states = self.make(gen2_client.AipaiGen2Client)
        paho = Mock()
        gen2._handle_connect(paho, None, {}, OK, None)
        paho.subscribe.assert_called_once()
        gen2._handle_message(None, None, types.SimpleNamespace(payload=b'{"x":1}'))
        self.assertEqual((states, messages), ([True], [{"x": 1}]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
