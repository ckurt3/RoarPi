from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
import os


def _float_between(
    values: Mapping[str, str], name: str, default: float, minimum: float, maximum: float
) -> float:
    raw = values.get(name, str(default))
    try:
        value = float(raw)
    except ValueError as error:
        raise ValueError(f"{name} must be a number, got {raw!r}") from error
    if not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum}")
    return value


def _positive_int(values: Mapping[str, str], name: str, default: int) -> int:
    raw = values.get(name, str(default))
    try:
        value = int(raw)
    except ValueError as error:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from error
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return value


@dataclass(frozen=True)
class Config:
    mqtt_host: str
    mqtt_port: int
    mqtt_username: str | None
    mqtt_password: str | None
    mqtt_client_id: str
    mqtt_base_topic: str
    discovery_prefix: str
    ambient_files: tuple[Path, ...]
    roar_files: tuple[Path, ...]
    ambient_volume: float
    roar_volume: float
    duck_volume: float
    fade_ms: int
    sample_rate: int
    audio_device: str | None
    mqtt_disconnect_timeout: int

    @classmethod
    def from_environ(cls, values: Mapping[str, str] | None = None) -> "Config":
        env = os.environ if values is None else values
        mqtt_host = env.get("ROARPI_MQTT_HOST", "homeassistant.local").strip()
        if not mqtt_host:
            raise ValueError("ROARPI_MQTT_HOST cannot be empty")

        base_topic = env.get("ROARPI_MQTT_BASE_TOPIC", "roarpi").strip().strip("/")
        if not base_topic:
            raise ValueError("ROARPI_MQTT_BASE_TOPIC cannot be empty")

        username = env.get("ROARPI_MQTT_USERNAME", "").strip() or None
        password = env.get("ROARPI_MQTT_PASSWORD") or None
        if password and not username:
            raise ValueError("ROARPI_MQTT_USERNAME is required when a password is set")

        return cls(
            mqtt_host=mqtt_host,
            mqtt_port=_positive_int(env, "ROARPI_MQTT_PORT", 1883),
            mqtt_username=username,
            mqtt_password=password,
            mqtt_client_id=env.get(
                "ROARPI_MQTT_CLIENT_ID", "roarpi-half-bath"
            ).strip(),
            mqtt_base_topic=base_topic,
            discovery_prefix=env.get(
                "ROARPI_DISCOVERY_PREFIX", "homeassistant"
            ).strip().strip("/"),
            ambient_files=tuple(
                Path(value.strip())
                for value in env.get(
                    "ROARPI_AMBIENT_FILES",
                    env.get("ROARPI_AMBIENT_FILE", "/opt/roarpi/audio/jungle.ogg"),
                ).split(",")
                if value.strip()
            ),
            roar_files=tuple(
                Path(value.strip())
                for value in env.get(
                    "ROARPI_ROAR_FILES",
                    env.get(
                        "ROARPI_ROAR_FILE",
                        "/opt/roarpi/audio/dinosaur-roar.wav",
                    ),
                ).split(",")
                if value.strip()
            ),
            ambient_volume=_float_between(
                env, "ROARPI_AMBIENT_VOLUME", 0.35, 0.0, 1.0
            ),
            roar_volume=_float_between(env, "ROARPI_ROAR_VOLUME", 1.00, 0.0, 1.0),
            duck_volume=_float_between(env, "ROARPI_DUCK_VOLUME", 0.35, 0.0, 1.0),
            fade_ms=_positive_int(env, "ROARPI_FADE_MS", 2000),
            sample_rate=_positive_int(env, "ROARPI_SAMPLE_RATE", 48000),
            audio_device=env.get("ROARPI_AUDIO_DEVICE", "").strip() or None,
            mqtt_disconnect_timeout=_positive_int(
                env, "ROARPI_MQTT_DISCONNECT_TIMEOUT", 300
            ),
        )

    @property
    def availability_topic(self) -> str:
        return f"{self.mqtt_base_topic}/availability"

    @property
    def ambient_command_topic(self) -> str:
        return f"{self.mqtt_base_topic}/ambient/set"

    @property
    def ambient_state_topic(self) -> str:
        return f"{self.mqtt_base_topic}/ambient/state"

    @property
    def roar_command_topic(self) -> str:
        return f"{self.mqtt_base_topic}/roar/play"
