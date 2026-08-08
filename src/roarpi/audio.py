from __future__ import annotations

import logging
import random
from pathlib import Path
from typing import Any

from roarpi.config import Config


LOGGER = logging.getLogger(__name__)


class PygameAudio:
    def __init__(self, config: Config) -> None:
        self._config = config
        self._pygame: Any = None
        self._ambient_files: list[Path] = []
        self._ambient_queue: list[Path] = []
        self._last_ambient_path: Path | None = None
        self._current_ambient_path: Path | None = None
        self._roar_sounds: list[tuple[Path, Any]] = []
        self._roar_queue: list[tuple[Path, Any]] = []
        self._last_roar_path: Path | None = None
        self._ambient_roar_queues: dict[Path, list[tuple[Path, Any]]] = {}
        self._last_ambient_roars: dict[Path, Path] = {}
        self._roar_channel: Any = None
        self._ambient_on = False
        self._ducked = False

    @property
    def has_roar(self) -> bool:
        return any(path.is_file() for path in self._config.roar_files)

    def start(self) -> None:
        for path in self._config.ambient_files:
            if path.is_file():
                self._ambient_files.append(path)
            else:
                LOGGER.warning("Configured ambient file not found: %s", path)
        if not self._ambient_files:
            raise FileNotFoundError("No configured ambient audio files were found")

        import pygame

        mixer_options: dict[str, Any] = {
            "frequency": self._config.sample_rate,
            "size": -16,
            "channels": 2,
            "buffer": 1024,
        }
        if self._config.audio_device:
            mixer_options["devicename"] = self._config.audio_device

        pygame.mixer.init(**mixer_options)
        LOGGER.info("Audio mixer initialized at %d Hz", self._config.sample_rate)
        pygame.mixer.set_num_channels(2)
        pygame.mixer.set_reserved(1)
        LOGGER.info(
            "Loaded ambient pool: %s",
            ", ".join(path.name for path in self._ambient_files),
        )

        self._pygame = pygame
        self._roar_channel = pygame.mixer.Channel(0)
        for path in self._config.roar_files:
            if not path.is_file():
                LOGGER.warning("Configured roar file not found: %s", path)
                continue
            sound = pygame.mixer.Sound(str(path))
            sound.set_volume(self._config.roar_volume)
            self._roar_sounds.append((path, sound))
        if self._roar_sounds:
            LOGGER.info(
                "Loaded roar pool: %s",
                ", ".join(path.name for path, _ in self._roar_sounds),
            )
        else:
            LOGGER.info("No roar file present; roar playback is disabled")

    def start_ambient(self) -> None:
        path = self._next_ambient()
        volume = (
            self._config.duck_volume if self._roar_is_playing() else self._config.ambient_volume
        )
        self._pygame.mixer.music.load(str(path))
        self._pygame.mixer.music.set_volume(volume)
        self._pygame.mixer.music.play(loops=-1, fade_ms=self._config.fade_ms)
        self._ambient_on = True
        self._current_ambient_path = path
        LOGGER.info("Rainforest ambience started: %s", path.name)

    def stop_ambient(self) -> None:
        if not self._ambient_on:
            return
        self._pygame.mixer.music.fadeout(self._config.fade_ms)
        self._ambient_on = False
        self._current_ambient_path = None
        self._ducked = False
        LOGGER.info("Jungle ambience stopping")

    def play_roar(self) -> None:
        if not self._roar_sounds:
            LOGGER.warning("Roar requested, but no roar audio file is installed")
            return
        if self._ambient_on:
            self._pygame.mixer.music.set_volume(self._config.duck_volume)
            self._ducked = True
        if self._ambient_on and self._current_ambient_path is not None:
            path, sound = self._next_roar_for_ambient(self._current_ambient_path)
        else:
            path, sound = self._next_roar()
        self._roar_channel.play(
            sound,
            fade_ms=self._config.fade_ms,
        )
        LOGGER.info("Roar started: %s", path.name)

    def tick(self) -> None:
        if self._ducked and not self._roar_is_playing():
            if self._ambient_on:
                self._pygame.mixer.music.set_volume(self._config.ambient_volume)
            self._ducked = False

    def shutdown(self) -> None:
        if self._pygame is None:
            return
        self._pygame.mixer.music.fadeout(250)
        self._pygame.mixer.quit()

    def _roar_is_playing(self) -> bool:
        return bool(self._roar_channel and self._roar_channel.get_busy())

    def _next_ambient(self) -> Path:
        if not self._ambient_queue:
            self._ambient_queue = random.sample(
                self._ambient_files, len(self._ambient_files)
            )
            if (
                len(self._ambient_queue) > 1
                and self._ambient_queue[0] == self._last_ambient_path
            ):
                self._ambient_queue[0], self._ambient_queue[1] = (
                    self._ambient_queue[1],
                    self._ambient_queue[0],
                )
        selected = self._ambient_queue.pop(0)
        self._last_ambient_path = selected
        return selected

    def _next_roar(self) -> tuple[Path, Any]:
        if not self._roar_queue:
            self._roar_queue = random.sample(self._roar_sounds, len(self._roar_sounds))
            if (
                len(self._roar_queue) > 1
                and self._roar_queue[0][0] == self._last_roar_path
            ):
                self._roar_queue[0], self._roar_queue[1] = (
                    self._roar_queue[1],
                    self._roar_queue[0],
                )
        selected = self._roar_queue.pop(0)
        self._last_roar_path = selected[0]
        return selected

    def _next_roar_for_ambient(self, ambient_path: Path) -> tuple[Path, Any]:
        queue = self._ambient_roar_queues.get(ambient_path, [])
        if not queue:
            queue = random.sample(self._roar_sounds, len(self._roar_sounds))
            last_roar_path = self._last_ambient_roars.get(ambient_path)
            if len(queue) > 1 and queue[0][0] == last_roar_path:
                queue[0], queue[1] = queue[1], queue[0]
            self._ambient_roar_queues[ambient_path] = queue
        selected = queue.pop(0)
        self._last_ambient_roars[ambient_path] = selected[0]
        return selected
