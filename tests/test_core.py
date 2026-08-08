import unittest

from roarpi.core import AudioController


class FakeAudio:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def start_ambient(self) -> None:
        self.calls.append("start")

    def stop_ambient(self) -> None:
        self.calls.append("stop")

    def play_roar(self) -> None:
        self.calls.append("roar")

    def tick(self) -> None:
        self.calls.append("tick")

    def shutdown(self) -> None:
        self.calls.append("shutdown")


class AudioControllerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.audio = FakeAudio()
        self.states: list[str] = []
        self.controller = AudioController(self.audio, self.states.append)

    def test_each_ambient_on_reselects_and_publishes_state(self) -> None:
        self.controller.set_ambient("ON")
        self.controller.set_ambient("on")
        self.controller.set_ambient("OFF")

        self.assertEqual(self.audio.calls, ["start", "start", "stop"])
        self.assertEqual(self.states, ["ON", "ON", "OFF"])
        self.assertFalse(self.controller.ambient_on)

    def test_play_reselects_ambient_and_keeps_state_on(self) -> None:
        self.controller.set_ambient("ON")
        self.controller.set_ambient("PLAY")

        self.assertEqual(self.audio.calls, ["start", "start"])
        self.assertEqual(self.states, ["ON", "ON"])
        self.assertTrue(self.controller.ambient_on)

    def test_invalid_ambient_command_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Unsupported ambient command"):
            self.controller.set_ambient("toggle")

    def test_roar_uses_independent_audio_action(self) -> None:
        self.controller.set_ambient("ON")
        self.controller.play_roar()

        self.assertEqual(self.audio.calls, ["start", "roar"])
        self.assertTrue(self.controller.ambient_on)


if __name__ == "__main__":
    unittest.main()
