from __future__ import annotations

import logging
import queue
import signal
import threading

from roarpi.audio import PygameAudio
from roarpi.config import Config
from roarpi.core import AudioController
from roarpi.mqtt_client import RoarMqtt


LOGGER = logging.getLogger(__name__)


def run() -> None:
    config = Config.from_environ()
    commands: queue.SimpleQueue[tuple[str, str]] = queue.SimpleQueue()
    stopping = threading.Event()

    def enqueue_command(command: str, payload: str) -> None:
        commands.put((command, payload))

    def request_stop(signum: int, frame: object) -> None:
        LOGGER.info("Stopping after signal %s", signum)
        stopping.set()

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)

    audio = PygameAudio(config)
    audio.start()
    mqtt_client = RoarMqtt(config, enqueue_command, audio.has_roar)
    controller = AudioController(audio, mqtt_client.publish_ambient_state)
    mqtt_client.start()

    try:
        while not stopping.wait(0.1):
            while True:
                try:
                    command, payload = commands.get_nowait()
                except queue.Empty:
                    break
                try:
                    if command == "ambient":
                        controller.set_ambient(payload)
                    elif command == "roar":
                        controller.play_roar()
                except (RuntimeError, ValueError) as error:
                    LOGGER.error("Command failed: %s", error)
            controller.tick()
            mqtt_client.ensure_healthy()
    finally:
        controller.shutdown()
        mqtt_client.stop()


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    try:
        run()
    except Exception:
        LOGGER.exception("RoarPi stopped unexpectedly")
        raise
