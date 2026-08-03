#!/usr/bin/bash
set -euo pipefail

if [[ "$EUID" -ne 0 ]]; then
    echo "Run this installer with sudo." >&2
    exit 1
fi

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

apt-get update
apt-get install -y alsa-utils mosquitto-clients python3-pygame python3-venv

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
if find "$project_dir/audio" -maxdepth 1 -type f ! -name README.md | /usr/bin/grep -q .; then
    cp "$project_dir"/audio/* /opt/roarpi/audio/
fi
chown -R root:root /opt/roarpi
find /opt/roarpi -type d -exec chmod 0755 {} +
find /opt/roarpi -type f -exec chmod 0644 {} +

python3 -m venv --system-site-packages /opt/roarpi/.venv
/opt/roarpi/.venv/bin/pip install --disable-pip-version-check --no-cache-dir \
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
echo "RoarPi installed. Configure /etc/roarpi/roarpi.env, add jungle.ogg, then run:"
echo "  sudo systemctl enable --now roarpi"
