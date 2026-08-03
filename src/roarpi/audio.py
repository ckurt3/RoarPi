from __future__ import annotations

import logging
from typing import Any

from roarpi.config import Config


LOGGER = logging.getLogger(__name__)


class PygameAudio:
    def __init__(self, config: Config) -> None:
        self._config = config
        self._pygame: Any = None
        self._roar_sound: Any = None
        self._roar_channel: Any = None
        self._ambient_on = False
        self._ducked = False

    @property
    def has_roar(self) -> bool:
        return self._config.roar_file.is_file()

    def start(self) -> None:
        if not self._config.ambient_file.is_file():
            raise FileNotFoundError(
                f"Ambient audio not found: {self._config.ambient_file}"
            )

        import pygame

        mixer_options: dict[str, Any] = {
            "frequency": 44100,
            "size": -16,
            "channels": 2,
            "buffer": 1024,
        }
        if self._config.audio_device:
            mixer_options["devicename"] = self._config.audio_device

        pygame.mixer.init(**mixer_options)
        pygame.mixer.set_num_channels(2)
        pygame.mixer.set_reserved(1)
        pygame.mixer.music.load(str(self._config.ambient_file))

        self._pygame = pygame
        self._roar_channel = pygame.mixer.Channel(0)
        if self.has_roar:
            self._roar_sound = pygame.mixer.Sound(str(self._config.roar_file))
            self._roar_sound.set_volume(self._config.roar_volume)
        else:
            LOGGER.info("No roar file present; roar playback is disabled")

    def start_ambient(self) -> None:
        if self._ambient_on:
            return
        volume = (
            self._config.duck_volume if self._roar_is_playing() else self._config.ambient_volume
        )
        self._pygame.mixer.music.set_volume(volume)
        self._pygame.mixer.music.play(loops=-1, fade_ms=self._config.fade_ms)
        self._ambient_on = True
        LOGGER.info("Jungle ambience started")

    def stop_ambient(self) -> None:
        if not self._ambient_on:
            return
        self._pygame.mixer.music.fadeout(self._config.fade_ms)
        self._ambient_on = False
        self._ducked = False
        LOGGER.info("Jungle ambience stopping")

    def play_roar(self) -> None:
        if self._roar_sound is None:
            LOGGER.warning("Roar requested, but no roar audio file is installed")
            return
        if self._ambient_on:
            self._pygame.mixer.music.set_volume(self._config.duck_volume)
            self._ducked = True
        self._roar_channel.play(
            self._roar_sound,
            fade_ms=self._config.fade_ms,
        )
        LOGGER.info("Roar started")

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
