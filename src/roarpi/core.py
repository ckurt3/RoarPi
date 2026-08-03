from __future__ import annotations

from collections.abc import Callable
from typing import Protocol


class AudioOutput(Protocol):
    def start_ambient(self) -> None: ...

    def stop_ambient(self) -> None: ...

    def play_roar(self) -> None: ...

    def tick(self) -> None: ...

    def shutdown(self) -> None: ...


class AudioController:
    def __init__(
        self, audio: AudioOutput, publish_ambient_state: Callable[[str], None]
    ) -> None:
        self._audio = audio
        self._publish_ambient_state = publish_ambient_state
        self._ambient_on = False

    @property
    def ambient_on(self) -> bool:
        return self._ambient_on

    def publish_current_state(self) -> None:
        self._publish_ambient_state("ON" if self._ambient_on else "OFF")

    def set_ambient(self, payload: str) -> None:
        command = payload.strip().upper()
        if command not in {"ON", "OFF"}:
            raise ValueError(f"Unsupported ambient command: {payload!r}")

        requested_on = command == "ON"
        if requested_on != self._ambient_on:
            if requested_on:
                self._audio.start_ambient()
            else:
                self._audio.stop_ambient()
            self._ambient_on = requested_on
        self.publish_current_state()

    def play_roar(self) -> None:
        self._audio.play_roar()

    def tick(self) -> None:
        self._audio.tick()

    def shutdown(self) -> None:
        self._audio.shutdown()
