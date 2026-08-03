from __future__ import annotations

from collections.abc import Callable
import json
import logging
import threading
import time

import paho.mqtt.client as mqtt

from roarpi import __version__
from roarpi.config import Config


LOGGER = logging.getLogger(__name__)


class RoarMqtt:
    def __init__(
        self,
        config: Config,
        enqueue_command: Callable[[str, str], None],
        has_roar: bool,
    ) -> None:
        self._config = config
        self._enqueue_command = enqueue_command
        self._has_roar = has_roar
        self._lock = threading.Lock()
        self._disconnected_since: float | None = time.monotonic()

        self._client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=config.mqtt_client_id,
        )
        if config.mqtt_username:
            self._client.username_pw_set(config.mqtt_username, config.mqtt_password)
        self._client.will_set(config.availability_topic, "offline", qos=1, retain=True)
        self._client.reconnect_delay_set(min_delay=1, max_delay=60)
        self._client.on_connect = self._on_connect
        self._client.on_disconnect = self._on_disconnect
        self._client.on_message = self._on_message

    def start(self) -> None:
        self._client.connect_async(
            self._config.mqtt_host, self._config.mqtt_port, keepalive=60
        )
        self._client.loop_start()

    def stop(self) -> None:
        if self._client.is_connected():
            self._client.publish(
                self._config.availability_topic,
                "offline",
                qos=1,
                retain=True,
            ).wait_for_publish(timeout=2)
            self._client.disconnect()
        self._client.loop_stop()

    def publish_ambient_state(self, state: str) -> None:
        self._client.publish(
            self._config.ambient_state_topic, state, qos=1, retain=True
        )

    def ensure_healthy(self) -> None:
        mqtt_thread = getattr(self._client, "_thread", None)
        if mqtt_thread is None or not mqtt_thread.is_alive():
            raise RuntimeError("MQTT network loop stopped")

        with self._lock:
            disconnected_since = self._disconnected_since
        if disconnected_since is None:
            return
        disconnected_for = time.monotonic() - disconnected_since
        if disconnected_for >= self._config.mqtt_disconnect_timeout:
            raise RuntimeError(f"MQTT disconnected for {disconnected_for:.0f}s")

    def _on_connect(
        self, client: mqtt.Client, userdata: object, flags: object, reason_code: object, properties: object
    ) -> None:
        if getattr(reason_code, "is_failure", False):
            LOGGER.error("MQTT connection rejected: %s", reason_code)
            return
        with self._lock:
            self._disconnected_since = None
        LOGGER.info("Connected to MQTT broker at %s", self._config.mqtt_host)
        client.subscribe(
            [
                (self._config.ambient_command_topic, 1),
                (self._config.roar_command_topic, 1),
                ("homeassistant/status", 0),
            ]
        )
        self._publish_discovery()
        client.publish(
            self._config.availability_topic, "online", qos=1, retain=True
        )

    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata: object,
        disconnect_flags: object,
        reason_code: object,
        properties: object,
    ) -> None:
        with self._lock:
            if self._disconnected_since is None:
                self._disconnected_since = time.monotonic()
        LOGGER.warning("MQTT disconnected: %s", reason_code)

    def _on_message(self, client: mqtt.Client, userdata: object, message: mqtt.MQTTMessage) -> None:
        payload = message.payload.decode("utf-8", errors="replace").strip()
        if message.topic == "homeassistant/status":
            if payload.lower() == "online":
                self._publish_discovery()
            return
        if message.topic == self._config.ambient_command_topic:
            self._enqueue_command("ambient", payload)
            return
        if message.topic == self._config.roar_command_topic and payload.upper() in {
            "PRESS",
            "PLAY",
        }:
            self._enqueue_command("roar", payload)

    def _publish_discovery(self) -> None:
        device = {
            "identifiers": ["roarpi-half-bath"],
            "name": "RoarPi",
            "manufacturer": "DIY",
            "model": "Raspberry Pi bathroom audio player",
            "sw_version": __version__,
            "suggested_area": "Half Bathroom",
        }
        switch_config = {
            "name": "Jungle ambience",
            "unique_id": "roarpi_half_bath_ambient",
            "default_entity_id": "switch.roarpi_jungle_ambience",
            "icon": "mdi:forest",
            "command_topic": self._config.ambient_command_topic,
            "state_topic": self._config.ambient_state_topic,
            "availability_topic": self._config.availability_topic,
            "payload_on": "ON",
            "payload_off": "OFF",
            "retain": True,
            "device": device,
            "origin": {"name": "RoarPi", "sw_version": __version__},
        }
        switch_topic = (
            f"{self._config.discovery_prefix}/switch/roarpi/ambient/config"
        )
        self._client.publish(
            switch_topic, json.dumps(switch_config), qos=1, retain=True
        )

        button_topic = f"{self._config.discovery_prefix}/button/roarpi/roar/config"
        if not self._has_roar:
            self._client.publish(button_topic, "", qos=1, retain=True)
            return
        button_config = {
            "name": "Roar",
            "unique_id": "roarpi_half_bath_roar",
            "default_entity_id": "button.roarpi_roar",
            "icon": "mdi:cat",
            "command_topic": self._config.roar_command_topic,
            "payload_press": "PRESS",
            "availability_topic": self._config.availability_topic,
            "device": device,
            "origin": {"name": "RoarPi", "sw_version": __version__},
        }
        self._client.publish(
            button_topic, json.dumps(button_config), qos=1, retain=True
        )
