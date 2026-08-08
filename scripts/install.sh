#!/usr/bin/bash
set -euo pipefail

if [[ "$EUID" -ne 0 ]]; then
    echo "Run this installer with sudo." >&2
    exit 1
fi

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

apt-get update
apt-get install -y \
    alsa-utils git-lfs mosquitto-clients python3-pygame python3-venv

if /usr/bin/git -C "$project_dir" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    invoking_user="${SUDO_USER:-root}"
    if [[ "$invoking_user" == "root" ]]; then
        /usr/bin/git -C "$project_dir" lfs pull
    else
        /usr/bin/sudo -u "$invoking_user" \
            /usr/bin/git -C "$project_dir" lfs pull
    fi
fi

while IFS= read -r -d '' audio_file; do
    if /usr/bin/head -c 43 "$audio_file" | /usr/bin/grep -Fqx \
        "version https://git-lfs.github.com/spec/v1"; then
        echo "Audio asset is still a Git LFS pointer: $audio_file" >&2
        echo "Install Git LFS and run 'git lfs pull' before installing." >&2
        exit 1
    fi
done < <(
    /usr/bin/find "$project_dir/audio" -type f \
        \( -name '*.mp3' -o -name '*.ogg' -o -name '*.wav' \) -print0
)

if amixer -c 0 scontrols | /usr/bin/grep -q "'PCM',0"; then
    amixer -c 0 sset PCM 90% unmute >/dev/null
    alsactl store 0
fi

if ! /usr/bin/id roarpi >/dev/null 2>&1; then
    /usr/sbin/useradd --system --home-dir /opt/roarpi --shell /usr/sbin/nologin roarpi
fi
/usr/sbin/usermod -a -G audio roarpi

install -d -o root -g root -m 0755 /opt/roarpi /opt/roarpi/src /opt/roarpi/audio
cp -R "$project_dir/src/roarpi" /opt/roarpi/src/
find "$project_dir/audio" -maxdepth 1 -type f ! -name README.md \
    -exec cp {} /opt/roarpi/audio/ \;
if [[ -d "$project_dir/audio/roars" ]]; then
    install -d -o root -g root -m 0755 /opt/roarpi/audio/roars
    cp "$project_dir"/audio/roars/* /opt/roarpi/audio/roars/
fi
if [[ -d "$project_dir/audio/ambiences" ]]; then
    install -d -o root -g root -m 0755 /opt/roarpi/audio/ambiences
    cp "$project_dir"/audio/ambiences/* /opt/roarpi/audio/ambiences/
fi
chown -R root:root /opt/roarpi/src /opt/roarpi/audio
find /opt/roarpi/src /opt/roarpi/audio -type d -exec chmod 0755 {} +
find /opt/roarpi/src /opt/roarpi/audio -type f -exec chmod 0644 {} +

python3 -m venv --system-site-packages /opt/roarpi/.venv
/opt/roarpi/.venv/bin/python -m pip install --disable-pip-version-check --no-cache-dir \
    --requirement "$project_dir/requirements.txt"

install -d -o root -g root -m 0700 /etc/roarpi
if [[ ! -f /etc/roarpi/roarpi.env ]]; then
    install -o root -g root -m 0600 \
        "$project_dir/config/roarpi.env.example" /etc/roarpi/roarpi.env
fi

install -o root -g root -m 0755 \
    "$project_dir/systemd/roarpi-network-recovery" \
    /usr/local/sbin/roarpi-network-recovery
install -o root -g root -m 0644 \
    "$project_dir/systemd/roarpi.service" /etc/systemd/system/roarpi.service

systemctl daemon-reload
echo "RoarPi installed. Review /etc/roarpi/roarpi.env, then run:"
echo "  sudo systemctl enable --now roarpi"
