#!/usr/bin/env bash
set -e
APP_NAME="adb-qr"
APP_DIR="/usr/share/$APP_NAME"
VENV_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/$APP_NAME/venv"

if python3 -c "import PySide6, qrcode" 2>/dev/null; then
    exec python3 "$APP_DIR/src/main.py" "$@"
fi

if [ ! -x "$VENV_DIR/bin/python" ]; then
    mkdir -p "$(dirname "$VENV_DIR")"
    python3 -m venv --system-site-packages "$VENV_DIR"
    "$VENV_DIR/bin/pip" install --quiet --upgrade pip PySide6 qrcode pillow
fi

exec "$VENV_DIR/bin/python" "$APP_DIR/src/main.py" "$@"
