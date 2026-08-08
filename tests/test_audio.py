import unittest
from pathlib import Path
from unittest.mock import patch

from roarpi.audio import PygameAudio
from roarpi.config import Config


class FakeMusic:
    def __init__(self) -> None:
        self.volumes: list[float] = []
        self.loads: list[str] = []
        self.play_calls: list[tuple[int, int]] = []

    def load(self, path: str) -> None:
        self.loads.append(path)

    def set_volume(self, volume: float) -> None:
        self.volumes.append(volume)

    def play(self, *, loops: int, fade_ms: int) -> None:
        self.play_calls.append((loops, fade_ms))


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
    def test_each_ambient_start_selects_then_loops_one_file(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        files = [Path("one.wav"), Path("two.wav"), Path("three.wav")]
        pygame = FakePygame()
        audio._ambient_files = files
        audio._pygame = pygame

        with patch("roarpi.audio.random.sample", return_value=files.copy()):
            audio.start_ambient()
            audio.start_ambient()

        self.assertEqual(pygame.mixer.music.loads, ["one.wav", "two.wav"])
        self.assertEqual(pygame.mixer.music.play_calls, [(-1, 2000), (-1, 2000)])

    def test_ambiences_are_shuffled_without_repeating_between_cycles(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        files = [Path("one.wav"), Path("two.wav"), Path("three.wav")]
        audio._ambient_files = files

        with patch(
            "roarpi.audio.random.sample",
            side_effect=[files.copy(), files.copy()],
        ):
            selected = [audio._next_ambient() for _ in range(6)]

        self.assertEqual(set(selected[:3]), set(files))
        self.assertEqual(set(selected[3:]), set(files))
        self.assertNotEqual(selected[2], selected[3])

    def test_roar_fades_in_without_ducking_ambience(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        sounds = [
            (Path("one.wav"), object()),
            (Path("two.wav"), object()),
            (Path("three.wav"), object()),
        ]
        channel = FakeChannel()
        pygame = FakePygame()
        audio._roar_sounds = sounds
        audio._roar_channel = channel
        audio._pygame = pygame
        audio._ambient_on = True

        with patch("roarpi.audio.random.sample", return_value=sounds.copy()):
            audio.play_roar()

        self.assertEqual(pygame.mixer.music.volumes, [0.35])
        self.assertEqual(channel.play_calls, [(sounds[0][1], 2000)])

    def test_roars_are_shuffled_without_repeating_between_cycles(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        sounds = [
            (Path("one.wav"), object()),
            (Path("two.wav"), object()),
            (Path("three.wav"), object()),
        ]
        audio._roar_sounds = sounds

        with patch(
            "roarpi.audio.random.sample",
            side_effect=[sounds.copy(), sounds.copy()],
        ):
            selected = [audio._next_roar()[0] for _ in range(6)]

        self.assertEqual(set(selected[:3]), {path for path, _ in sounds})
        self.assertEqual(set(selected[3:]), {path for path, _ in sounds})
        self.assertNotEqual(selected[2], selected[3])

    def test_each_ambient_has_an_independent_roar_shuffle(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        first_ambient = Path("first-jungle.wav")
        second_ambient = Path("second-jungle.wav")
        sounds = [
            (Path("one.wav"), object()),
            (Path("two.wav"), object()),
            (Path("three.wav"), object()),
        ]
        audio._roar_sounds = sounds

        with patch(
            "roarpi.audio.random.sample",
            side_effect=[sounds.copy(), list(reversed(sounds))],
        ):
            first_jungle_roars = [
                audio._next_roar_for_ambient(first_ambient)[0] for _ in range(3)
            ]
            second_jungle_roars = [
                audio._next_roar_for_ambient(second_ambient)[0] for _ in range(3)
            ]

        self.assertEqual(first_jungle_roars, [path for path, _ in sounds])
        self.assertEqual(
            second_jungle_roars,
            [path for path, _ in reversed(sounds)],
        )

    def test_ambient_roar_shuffle_avoids_cycle_boundary_repeat(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        ambient = Path("jungle.wav")
        sounds = [
            (Path("one.wav"), object()),
            (Path("two.wav"), object()),
            (Path("three.wav"), object()),
        ]
        audio._roar_sounds = sounds

        with patch(
            "roarpi.audio.random.sample",
            side_effect=[sounds.copy(), list(reversed(sounds))],
        ):
            selected = [
                audio._next_roar_for_ambient(ambient)[0] for _ in range(6)
            ]

        self.assertEqual(set(selected[:3]), {path for path, _ in sounds})
        self.assertEqual(set(selected[3:]), {path for path, _ in sounds})
        self.assertNotEqual(selected[2], selected[3])

    def test_roar_uses_the_current_ambients_shuffle(self) -> None:
        config = Config.from_environ({})
        audio = PygameAudio(config)
        ambient = Path("jungle.wav")
        sounds = [
            (Path("one.wav"), object()),
            (Path("two.wav"), object()),
        ]
        channel = FakeChannel()
        pygame = FakePygame()
        audio._current_ambient_path = ambient
        audio._ambient_on = True
        audio._roar_sounds = sounds
        audio._roar_channel = channel
        audio._pygame = pygame

        with patch(
            "roarpi.audio.random.sample",
            return_value=list(reversed(sounds)),
        ):
            audio.play_roar()

        self.assertEqual(channel.play_calls, [(sounds[1][1], 2000)])


if __name__ == "__main__":
    unittest.main()
