#!/usr/bin/env bash
set -e
APP_NAME="adb-qr"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if command -v pacman >/dev/null 2>&1; then
    sudo pacman -S --needed --noconfirm python pyside6 qt6-svg python-qrcode python-pillow android-tools
elif command -v apt-get >/dev/null 2>&1; then
    sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip libglib2.0-0 libgssapi-krb5-2 libxrender1 libxtst6 libsm6 libice6 adb avahi-utils
elif command -v dnf >/dev/null 2>&1; then
    sudo dnf install -y python3 python3-pyside6 python3-qrcode python3-pillow android-tools
elif command -v zypper >/dev/null 2>&1; then
    sudo zypper install -y python3 python3-pyside6 python3-qrcode python3-Pillow android-tools
fi

if command -v ufw >/dev/null 2>&1 && sudo ufw status | grep -q "Status: active"; then
    sudo ufw allow proto udp to any port 5353 comment "ADB mDNS discovery" >/dev/null 2>&1 || true
fi

sudo mkdir -p "/usr/share/$APP_NAME/src" "/usr/share/$APP_NAME/icons" "/usr/share/icons/hicolor/scalable/apps"
sudo cp "$SCRIPT_DIR/src/main.py" "/usr/share/$APP_NAME/src/main.py"
sudo cp "$SCRIPT_DIR/icons/adb-qr.svg" "/usr/share/$APP_NAME/icons/adb-qr.svg"
sudo cp "$SCRIPT_DIR/icons/adb-qr.svg" "/usr/share/icons/hicolor/scalable/apps/adb-qr.svg"
sudo cp "$SCRIPT_DIR/compat/launcher.sh" "/usr/bin/$APP_NAME"
sudo chmod +x "/usr/bin/$APP_NAME"
sudo cp "$SCRIPT_DIR/adb-qr.desktop" "/usr/share/applications/adb-qr.desktop"
echo "Установка завершена! Запускайте через меню приложений или командой adb-qr"
