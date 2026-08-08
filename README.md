# RoarPi

RoarPi turns a Raspberry Pi 4 into a Home Assistant-controlled bathroom audio
player. Home Assistant owns the motion logic; the Pi subscribes to MQTT and
plays audio through its 3.5 mm output.

The first milestone is intentionally small:

- A configured bathroom occupancy sensor turning on starts a looping jungle
  ambience.
- Five continuous minutes with occupancy off stops the ambience.
- MQTT discovery exposes a manual rainforest ambience switch in Home Assistant.
- Each ambience `ON` or `PLAY` command selects one recording and loops only that
  recording; another command selects again and restarts playback. The Node-RED
  flow sends `ON` only when occupancy changes to occupied, so the recording
  stays fixed throughout that visit.
- A second mixer channel fades a randomized T-Rex roar over the jungle. Each
  jungle dynamically gets its own shuffle of all configured roars so every
  jungle/roar combination is exercised before that jungle repeats a roar.

## MQTT contract

| Topic | Direction | Retained | Meaning |
| --- | --- | --- | --- |
| `roarpi/ambient/set` | Home Assistant to Pi | Yes | `ON` or `PLAY` selects/restarts; `OFF` stops |
| `roarpi/ambient/state` | Pi to Home Assistant | Yes | Applied `ON` or `OFF` state |
| `roarpi/roar/play` | Home Assistant to Pi | No | `PRESS` or `PLAY` triggers one roar |
| `roarpi/availability` | Pi to Home Assistant | Yes | `online` or `offline` |

Retaining the ambient command allows the Pi to recover the current desired
state after a restart. The one-shot roar command is never retained.

## Repository layout

- `src/roarpi/`: MQTT service and audio mixer
- `node_red/`: importable Node-RED flow for the five-minute motion behavior
- `systemd/`: service and network recovery units
- `config/roarpi.env.example`: deployment configuration without secrets
- `scripts/install.sh`: Raspberry Pi installation helper
- `audio/`: local audio assets for the jungle loop and randomized roar pool
- [`AUDIO_CATALOG.md`](AUDIO_CATALOG.md): live rotations, audition candidates,
  descriptions, sources, and licenses

## License

RoarPi's source code is available under the [MIT License](LICENSE). Bundled
audio retains its original public-domain or Creative Commons terms; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Local tests

The unit tests exercise the command/state behavior without requiring an audio
device or MQTT broker:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Raspberry Pi installation

The target is Raspberry Pi OS Lite 64-bit with SSH and Wi-Fi configured during
imaging. Audio assets use Git LFS, so install it before cloning:

```bash
sudo apt update
sudo apt install -y git git-lfs
git lfs install
git clone https://github.com/ckurt3/RoarPi.git
cd RoarPi
sudo ./scripts/install.sh
sudoedit /etc/roarpi/roarpi.env
sudo systemctl enable --now roarpi
```

The installer also installs Git LFS and runs `git lfs pull` for Git checkouts
before copying audio. It rejects unresolved LFS pointer files, creates a
dedicated `roarpi` service account, installs the Python and ALSA dependencies,
and keeps MQTT credentials in `/etc/roarpi/roarpi.env` with mode `0600`.
GitHub source ZIP archives exclude LFS objects by default, so clone the
repository instead of using **Download ZIP**.

## Bring-up checks

List playback devices and test the analog output before starting the service:

```bash
aplay -l
amixer -c 0 get PCM
speaker-test -D plughw:CARD=Headphones,DEV=0 -c 2 -t sine -l 1
```

The installer sets the Pi analog `PCM` mixer to 90%, approximately -6.6 dB.
The raw ALSA percentage is not a normal listening-volume scale; 45% is about
-54.5 dB on this hardware and is effectively silent.

Then inspect the service and send manual commands:

```bash
sudo systemctl status roarpi
sudo journalctl -u roarpi -f

mosquitto_pub -h homeassistant.local -u roarpi -P 'REDACTED' \
  -t roarpi/ambient/set -m ON -r
mosquitto_pub -h homeassistant.local -u roarpi -P 'REDACTED' \
  -t roarpi/ambient/set -m OFF -r
```

The reusable Node-RED flow in `node_red/half-bath-jungle.json` intentionally
leaves the Home Assistant server and motion entity unconfigured. Follow
`node_red/README.md`, then deploy it after the Pi appears as an MQTT device.
