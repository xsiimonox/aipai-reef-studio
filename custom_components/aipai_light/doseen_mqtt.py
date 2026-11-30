"""DOSEEN/AIPAI cloud MQTT helpers shared by the Aquarium integrations.

Shared module 1.0.0. Identical copies live in aipai-reef-studio (aipai_light)
and ha-aipai-ato (aipai_ato). Do not edit a copy on its own: change the
source and run sync_shared_code.py, which copies it into every repository.

Only broker details, topics, client creation and payload decoding are shared.
Device commands stay in each integration.
"""
from __future__ import annotations

import json
import secrets
from typing import Any

import paho.mqtt.client as mqtt

# Values hardcoded in the vendor apps (DOSEEN / AIPAI).
BROKER_HOST = "mqtt.doseen.com"
BROKER_PORT_TCP = 1883
BROKER_PORT_WEBSOCKET = 8083
BROKER_WEBSOCKET_PATH = "/mqtt"
BROKER_USERNAME = "aplus"
BROKER_PASSWORD = "19491001"

#: Device families and their topic prefix: <prefix>/<serial>/mob and .../dev
KIND_LIGHT = "light"
KIND_WATER = "water"


def command_topic(kind: str, serial: str) -> str:
    """Topic the app (and Home Assistant) publishes commands on."""
    return f"{kind}/{serial}/mob"


def device_topic(kind: str, serial: str) -> str:
    """Topic the device answers on, for any requester."""
    return f"{kind}/{serial}/dev"


def client_id(prefix: str, suffix: str | None = None) -> str:
    """Client id that never collides with the vendor app.

    The broker allows one connection per client id. When Home Assistant reuses
    the app's id, both evict each other every few seconds.
    """
    return f"{prefix}-HA-{suffix or secrets.token_hex(3)}"


def create_client(
    client_id_: str,
    *,
    websocket: bool = False,
    username: str = BROKER_USERNAME,
    password: str = BROKER_PASSWORD,
) -> mqtt.Client:
    """paho client with callback API v2, credentials and backoff reconnects."""
    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=client_id_,
        clean_session=True,
        transport="websockets" if websocket else "tcp",
    )
    if websocket:
        client.ws_set_options(path=BROKER_WEBSOCKET_PATH)
    client.username_pw_set(username, password)
    client.reconnect_delay_set(min_delay=2, max_delay=60)
    return client


def decode_payload(payload: bytes) -> dict[str, Any] | None:
    """Decode a device message; None for non-JSON or non-object payloads."""
    try:
        data = json.loads(payload.decode("utf-8", "ignore"))
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


def is_success(reason_code: Any) -> bool:
    """True for a successful connect reason code (paho v2 ReasonCode or int)."""
    failure = getattr(reason_code, "is_failure", None)
    return not failure if isinstance(failure, bool) else reason_code == 0
