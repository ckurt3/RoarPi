import unittest

from roarpi.audio import PygameAudio
from roarpi.config import Config


class FakeMusic:
    def __init__(self) -> None:
        self.volumes: list[float] = []

    def set_volume(self, volume: float) -> None:
        self.volumes.append(volume)


class FakeMixer:
    def __init__(self) -> None:
        self.music = FakeMusic()


class FakePygame:
    def __init__(self) -> None:
        self.mixer = FakeMixer()


class FakeChannel:
    def __init__(self) -> None:
        self.play_calls: list[tuple[object, int]] = []

    def play(self, sound: object, *, fade_ms: int) -> None:
        self.play_calls.append((sound, fade_ms))

    def get_busy(self) -> bool:
        return bool(self.play_calls)


class PygameAudioTests(unittest.TestCase):
    def test_roar_fades_in_without_ducking_ambience(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        sound = object()
        channel = FakeChannel()
        pygame = FakePygame()
        audio._roar_sound = sound
        audio._roar_channel = channel
        audio._pygame = pygame
        audio._ambient_on = True

        audio.play_roar()

        self.assertEqual(pygame.mixer.music.volumes, [0.35])
        self.assertEqual(channel.play_calls, [(sound, 2000)])


if __name__ == "__main__":
    unittest.main()
