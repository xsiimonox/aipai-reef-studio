"""Thin wrapper around paho-mqtt for talking to the AIPAI/doseen cloud broker.

Connects over MQTT-over-WebSocket (plain, not TLS - matching the vendor app),
using the broker credentials the app itself uses.
"""
from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from typing import Any

from .doseen_mqtt import (
    BROKER_HOST,
    BROKER_PORT_WEBSOCKET,
    KIND_LIGHT,
    client_id,
    command_topic,
    create_client,
    decode_payload,
    device_topic,
    is_success,
)

_LOGGER = logging.getLogger(__name__)


class AipaiMqttClient:
    """One MQTT connection dedicated to a single light (mirrors the app)."""

    def __init__(
        self,
        serial: str,
        on_message: Callable[[dict[str, Any]], None],
        on_connection_change: Callable[[bool], None] | None = None,
    ) -> None:
        self._serial = serial
        self._on_message = on_message
        self._on_connection_change = on_connection_change

        # Use a client id UNIQUE to this HA connection. The vendor app connects
        # as "A8SE8-<serial>-MOB"; MQTT allows only one connection per client id,
        # so if HA used that same id the broker would kick whichever connected
        # second - HA and the app endlessly evicting each other. That is exactly
        # the "the light appears then drops off" symptom, and it bites whichever
        # light you currently have open in the app. A per-connection random
        # suffix means HA never collides with the app (or another HA, or a probe).
        # The device replies to light/<serial>/dev for ANY requester and accepts
        # commands on light/<serial>/mob from anyone, so the id can be anything.
        self._client = create_client(client_id(f"A8SE8-{serial}"), websocket=True)
        self._client.on_connect = self._handle_connect
        self._client.on_disconnect = self._handle_disconnect
        self._client.on_message = self._handle_message

    def connect(self) -> None:
        self._client.connect(BROKER_HOST, BROKER_PORT_WEBSOCKET, keepalive=60)
        self._client.loop_start()

    def disconnect(self) -> None:
        self._client.loop_stop()
        self._client.disconnect()

    def _handle_connect(self, client, userdata, flags, rc, properties=None) -> None:  # noqa: ANN001
        connected = is_success(rc)
        if connected:
            client.subscribe(device_topic(KIND_LIGHT, self._serial))
        else:
            _LOGGER.warning("AIPAI broker connect failed for %s: rc=%s", self._serial, rc)
        if self._on_connection_change:
            self._on_connection_change(connected)

    def _handle_disconnect(self, client, userdata, flags, rc, properties=None) -> None:  # noqa: ANN001
        if self._on_connection_change:
            self._on_connection_change(False)

    def _handle_message(self, client, userdata, msg) -> None:  # noqa: ANN001
        payload = decode_payload(msg.payload)
        if payload is not None:
            self._on_message(payload)

    def _publish(self, msg_type: str, msg: str) -> None:
        self._client.publish(command_topic(KIND_LIGHT, self._serial), json.dumps({"type": msg_type, "msg": msg}))

    def request_state(self) -> None:
        self._publish("readconfig", "read=config")

    def set_channel(self, letter: str, value_cmd: int) -> None:
        """Live per-channel set, 0..1023. Instant, non-persistent."""
        value_cmd = max(0, min(1023, int(value_cmd)))
        self._publish(f"{letter}{value_cmd}", f"{letter}={value_cmd}")

    def save_config(self, save_msg: str) -> None:
        """Persist full state (levels + schedule). Always powers the light on."""
        self._publish("saveconfig", save_msg)

    def sync_clock(self, epoch: int | None = None) -> None:
        """Set the device clock. `epoch` is UTC seconds; defaults to now."""
        ts = int(time.time()) if epoch is None else int(epoch)
        self._publish("clock", f"clock={ts}")

    def set_moon(
        self,
        color_hex: str,
        level_255: int,
        start_hhmm: float,
        end_hhmm: float,
        run: bool,
        save: bool = True,
    ) -> None:
        """Publish a moonSet command (moonSave 1=persist, 0=live preview)."""
        payload = {
            "type": "moonSet",
            "moonSave": 1 if save else 0,
            "moonColor": color_hex,
            "moonLevel": max(0, min(255, int(level_255))),
            "moonStart": round(float(start_hhmm), 2),
            "moonEnd": round(float(end_hhmm), 2),
            "moonRun": 1 if run else 0,
        }
        self._client.publish(command_topic(KIND_LIGHT, self._serial), json.dumps(payload))

    def restart(self) -> None:
        self._publish("noderestart", "node=restart")
