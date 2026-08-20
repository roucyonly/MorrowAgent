#!/usr/bin/env bash
set -euo pipefail

APP_DIR=/opt/myhealth
ENV_DIR=/etc/myhealth

if [[ "${EUID}" -ne 0 ]]; then
  echo "Run as root."
  exit 1
fi

mkdir -p "$APP_DIR" "$ENV_DIR"
dnf install -y python3 python3-pip python3-devel gcc git curl tar

python3 -m venv "$APP_DIR/.venv" || {
  echo "Unable to create a Python virtual environment."
  exit 1
}

"$APP_DIR/.venv/bin/python" -m pip install --upgrade "pip<22" setuptools wheel

if [[ ! -f "$ENV_DIR/myhealth.env" ]]; then
  install -m 600 /dev/null "$ENV_DIR/myhealth.env"
  echo "Created $ENV_DIR/myhealth.env. Fill OSS credentials before starting any service."
fi

install -m 0644 deploy/myhealth-rule-engine.service /etc/systemd/system/myhealth-rule-engine.service
install -m 0644 deploy/myhealth-rule-engine.timer /etc/systemd/system/myhealth-rule-engine.timer
install -m 0644 deploy/myhealth-clawbot.service /etc/systemd/system/myhealth-clawbot.service
systemctl daemon-reload

echo "Bootstrap complete."
echo "Next: copy the project to $APP_DIR, install requirements, fill $ENV_DIR/myhealth.env, and enable myhealth-clawbot.service."
