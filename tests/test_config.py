from pathlib import Path
import unittest

from roarpi.config import Config


class ConfigTests(unittest.TestCase):
    def test_defaults_match_mqtt_contract(self) -> None:
        config = Config.from_environ({})

        self.assertEqual(config.mqtt_host, "homeassistant.local")
        self.assertEqual(config.ambient_command_topic, "roarpi/ambient/set")
        self.assertEqual(config.ambient_state_topic, "roarpi/ambient/state")
        self.assertEqual(config.roar_command_topic, "roarpi/roar/play")
        self.assertEqual(
            config.ambient_files,
            (Path("/opt/roarpi/audio/jungle.ogg"),),
        )
        self.assertEqual(
            config.roar_files,
            (Path("/opt/roarpi/audio/dinosaur-roar.wav"),),
        )
        self.assertEqual(config.roar_volume, 1.00)
        self.assertEqual(config.duck_volume, 0.35)
        self.assertEqual(config.sample_rate, 48000)

    def test_topic_prefix_is_normalized(self) -> None:
        config = Config.from_environ({"ROARPI_MQTT_BASE_TOPIC": "/half-bath/"})

        self.assertEqual(config.availability_topic, "half-bath/availability")

    def test_invalid_volume_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "ROARPI_AMBIENT_VOLUME"):
            Config.from_environ({"ROARPI_AMBIENT_VOLUME": "1.2"})

    def test_password_requires_username(self) -> None:
        with self.assertRaisesRegex(ValueError, "ROARPI_MQTT_USERNAME"):
            Config.from_environ({"ROARPI_MQTT_PASSWORD": "secret"})

    def test_multiple_roar_files_are_parsed(self) -> None:
        config = Config.from_environ(
            {"ROARPI_ROAR_FILES": "/audio/one.wav, /audio/two.mp3"}
        )

        self.assertEqual(
            config.roar_files,
            (Path("/audio/one.wav"), Path("/audio/two.mp3")),
        )

    def test_multiple_ambient_files_are_parsed(self) -> None:
        config = Config.from_environ(
            {"ROARPI_AMBIENT_FILES": "/audio/one.ogg, /audio/two.wav"}
        )

        self.assertEqual(
            config.ambient_files,
            (Path("/audio/one.ogg"), Path("/audio/two.wav")),
        )


if __name__ == "__main__":
    unittest.main()
