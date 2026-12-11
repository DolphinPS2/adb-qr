#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT_DIR/dist"
VER="1.0.0"
rm -rf "$DIST" && mkdir -p "$DIST"

DEB_DIR="$DIST/deb_build"
mkdir -p "$DEB_DIR/DEBIAN" "$DEB_DIR/usr/share/adb-qr/src" "$DEB_DIR/usr/share/adb-qr/icons" \
         "$DEB_DIR/usr/share/icons/hicolor/scalable/apps" "$DEB_DIR/usr/bin" "$DEB_DIR/usr/share/applications"
cp "$ROOT_DIR/src/main.py" "$DEB_DIR/usr/share/adb-qr/src/"
cp "$ROOT_DIR/icons/adb-qr.svg" "$DEB_DIR/usr/share/adb-qr/icons/"
cp "$ROOT_DIR/icons/adb-qr.svg" "$DEB_DIR/usr/share/icons/hicolor/scalable/apps/"
cp "$ROOT_DIR/compat/launcher.sh" "$DEB_DIR/usr/bin/adb-qr"
cp "$ROOT_DIR/adb-qr.desktop" "$DEB_DIR/usr/share/applications/"
cat << "DEBCTL" > "$DEB_DIR/DEBIAN/control"
Package: adb-qr
Version: 1.0.0
Section: utils
Priority: optional
Architecture: all
Depends: python3, python3-venv, python3-pip, adb
Maintainer: DolphinPS2 <dev@example.com>
Description: Подключение Android по Wi-Fi через QR-код
DEBCTL
dpkg-deb --build "$DEB_DIR" "$DIST/adb-qr_${VER}_all.deb"
rm -rf "$DEB_DIR"

if command -v makepkg >/dev/null 2>&1; then
    (cd "$ROOT_DIR/packaging/aur" && PKGDEST="$DIST" makepkg -f --nodeps)
fi

APPDIR="$DIST/adb-qr.AppDir"
mkdir -p "$APPDIR/usr/share/adb-qr/src" "$APPDIR/usr/share/adb-qr/icons" "$APPDIR/usr/share/metainfo" "$APPDIR/usr/bin"
cp "$ROOT_DIR/src/main.py" "$APPDIR/usr/share/adb-qr/src/"
cp "$ROOT_DIR/icons/adb-qr.svg" "$APPDIR/usr/share/adb-qr/icons/"
cp "$ROOT_DIR/icons/adb-qr.svg" "$APPDIR/adb-qr.svg"
ln -sf adb-qr.svg "$APPDIR/.DirIcon"
cp "$ROOT_DIR/adb-qr.desktop" "$APPDIR/adb-qr.desktop"
cat << "APPDATA" > "$APPDIR/usr/share/metainfo/adb-qr.appdata.xml"
<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
  <id>io.github.dolphinps2.adb-qr</id>
  <metadata_license>MIT</metadata_license>
  <project_license>MIT</project_license>
  <name>ADB QR Connect</name>
  <summary>Подключение Android по Wi-Fi через QR-код</summary>
  <description><p>Графическая утилита для мгновенного сопряжения и подключения Android по ADB через QR-код.</p></description>
  <launchable type="desktop-id">adb-qr.desktop</launchable>
</component>
APPDATA
cp "$ROOT_DIR/compat/launcher.sh" "$APPDIR/AppRun"
chmod +x "$APPDIR/AppRun"

BASE="https://github.com"
URL_PATH="/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"
curl -fsSL "${BASE}${URL_PATH}" -o "$DIST/appimagetool"
chmod +x "$DIST/appimagetool"
if file "$DIST/appimagetool" | grep -q "ELF"; then
    ARCH=x86_64 "$DIST/appimagetool" --appimage-extract-and-run "$APPDIR" "$DIST/adb-qr-${VER}-x86_64.AppImage"
fi
rm -rf "$APPDIR" "$DIST/appimagetool"

TAR_PAYLOAD="$DIST/payload.tar.gz"
tar -czf "$TAR_PAYLOAD" -C "$ROOT_DIR" src icons compat adb-qr.desktop
cat << "RUNHDR" > "$DIST/adb-qr-${VER}-linux.run"
#!/usr/bin/env bash
set -e
TMP=$(mktemp -d)
ARCHIVE_LINE=$(awk "/^__ARCHIVE_BELOW__/ {print NR + 1; exit 0; }" "$0")
tail -n+"$ARCHIVE_LINE" "$0" | tar -xz -C "$TMP"
bash "$TMP/compat/install_universal.sh"
rm -rf "$TMP"
exit 0
__ARCHIVE_BELOW__
RUNHDR
cat "$TAR_PAYLOAD" >> "$DIST/adb-qr-${VER}-linux.run"
chmod +x "$DIST/adb-qr-${VER}-linux.run"
rm -f "$TAR_PAYLOAD"

GUI_DIR="$DIST/adb-qr-gui-installer"
mkdir -p "$GUI_DIR"
cp -r "$ROOT_DIR/src" "$ROOT_DIR/icons" "$ROOT_DIR/compat" "$ROOT_DIR/adb-qr.desktop" "$GUI_DIR/"
cat << "GUIDESK" > "$GUI_DIR/INSTALL.desktop"
[Desktop Entry]
Name=Установить ADB QR Connect
Exec=bash -c "cd \"\$(dirname \"%k\")\" && bash compat/install_universal.sh; read -p \"Нажмите Enter...\""
Icon=system-software-install
Terminal=true
Type=Application
GUIDESK
chmod +x "$GUI_DIR/INSTALL.desktop"
tar -czf "$DIST/adb-qr-${VER}-gui-installer.tar.gz" -C "$DIST" "adb-qr-gui-installer"
rm -rf "$GUI_DIR"
