#!/usr/bin/env python3
import os, sys, fcntl, random, secrets, subprocess, threading, time
from pathlib import Path
from PySide6.QtCore import Qt, Signal, QObject, QByteArray
from PySide6.QtGui import QImage, QPixmap, QIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QSlider, QSystemTrayIcon, QMenu
import qrcode

APP_NAME = "adb-qr"
CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / APP_NAME
DATA_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / APP_NAME
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
THEME_FILE = CONFIG_DIR / "theme_idx.txt"
BRIGHT_FILE = CONFIG_DIR / "brightness.txt"

SKINS = [
    {"name": "КАРБОН", "sub": "КАРБОН СТУДИЯ ПРО", "c": ["#0D1117","#07090D","#101C26","#0A1118","#00E5FF","#00E5FF","#8B949E","#00E676","#161B22","#0D1117","#30363D","#1F2630","#303B4A","#80DEEA","#283240","#1B222C","#44546A","#FFFFFF","#132733","#0097A7","#1B3B4B","#112631","#84FFFF","#E53935","#9A0007","#FF8A80","#00E5FF","#07090D"]},
    {"name": "ЗОЛОТО", "sub": "ЗОЛОТО КИНОЗАЛА • 7.1", "c": ["#121016","#090A0F","#241C18","#131116","#D4AF37","#FFD54F","#B0BEC5","#69F0AE","#1C2029","#12151C","#3A4252","#252B37","#3D4759","#FFD54F","#323A4A","#222834","#546178","#F5F7FA","#2C251B","#8C6D23","#4A3B1C","#2E2410","#FFE082","#D32F2F","#8E0000","#FF8A80","#D4AF37","#121016"]},
    {"name": "РУБИН", "sub": "РУБИНОВЫЙ БАРХАТ", "c": ["#1A0B12","#0B0408","#2B101B","#16080E","#E57373","#FFCDD2","#D7CCC8","#FFD54F","#26121B","#170A10","#5C2B3D","#331824","#6D354A","#FFAB91","#472232","#2E1520","#8A455E","#FFF8F9","#38191E","#B71C1C","#63242D","#3D141A","#FFE082","#D50000","#7F0000","#FF8A80","#FF8A80","#1A0B12"]},
    {"name": "ИЗУМРУД", "sub": "ИЗУМРУДНЫЙ ЗАЛ HI-FI", "c": ["#0A1713","#050C09","#0E261E","#071410","#00E676","#69F0AE","#A5D6A7","#FFD54F","#112620","#0A1713","#264D40","#17332B","#2E6151","#80CBC4","#1F453A","#132B24","#3D7A68","#E8F5E9","#122E24","#00C853","#1B4D3B","#0F2E23","#B9F6CA","#D32F2F","#8E0000","#FF8A80","#00E676","#050C09"]},
    {"name": "САПФИР", "sub": "ПОЛУНОЧНЫЙ САПФИР", "c": ["#0A1124","#050812","#0F1D3D","#081024","#40C4FF","#80D8FF","#90CAF9","#69F0AE","#111D3B","#0B1326","#29437A","#182852","#335499","#82B1FF","#21376E","#15244A","#446EC4","#F0F7FF","#132A4A","#00B0FF","#1D4375","#112847","#84FFFF","#D32F2F","#8E0000","#FF8A80","#40C4FF","#0A1124"]},
    {"name": "АМЕТИСТ", "sub": "НЕОНОВЫЙ АМЕТИСТ", "c": ["#140B24","#090412","#22123D","#110821","#E040FB","#EA80FC","#CE93D8","#69F0AE","#1E1136","#120A21","#4A2B80","#29184A","#5C369E","#E1BEE7","#382163","#231440","#7546C7","#F3E5F5","#261442","#AA00FF","#3F216E","#261345","#F8BBD0","#D32F2F","#8E0000","#FF8A80","#E040FB","#140B24"]},
    {"name": "ЯНТАРЬ", "sub": "ТЁПЛЫЙ ЛАМПОВЫЙ ЯНТАРЬ", "c": ["#1C1308","#0F0A04","#2E1E0B","#170F05","#FFA000","#FFCA28","#FFE082","#69F0AE","#2B1D0E","#1A1108","#61421F","#3B2813","#7A5326","#FFD54F","#4F361A","#332210","#996830","#FFF8E1","#38240D","#FF8F00","#5E3C16","#3B250D","#FFE082","#C62828","#7F0000","#FF8A80","#FFA000","#1C1308"]},
    {"name": "ОРЕХ", "sub": "ВИНТАЖНЫЙ ОРЕХ 70-Х", "c": ["#21140E","#110906","#1A241E","#0E1411","#A1887F","#FFCC80","#BCAAA4","#69F0AE","#3B2419","#24150E","#6D4C41","#4A2E20","#795548","#FFE0B2","#5D3A29","#3E261B","#8D6E63","#FFF3E0","#33261A","#A1887F","#5C432C","#382819","#FFE082","#C62828","#7F0000","#FFAB91","#FFCC80","#21140E"]},
    {"name": "СЕРЕБРО", "sub": "КЛАССИЧЕСКИЙ АЛЮМИНИЙ", "c": ["#B8BEC6","#8E96A0","#1A2421","#0F1714","#4E5D6C","#FFB300","#80CBC4","#69F0AE","#DCE1E7","#C2C9D2","#788492","#CBD2DB","#9AA5B4","#1C2530","#F5F7FA","#D5DCE4","#8C98A6","#11161D","#B6C0CC","#6C7A89","#E8EDF2","#C5CED8","#0D131A","#E53935","#B71C1C","#7F0000","#1C2530","#FFFFFF"]},
    {"name": "ТИТАН", "sub": "ОРУЖЕЙНЫЙ ТИТАН", "c": ["#1E2226","#121417","#262C33","#161A1F","#90A4AE","#ECEFF1","#B0BEC5","#69F0AE","#2B3036","#1C2024","#4F5863","#353B42","#5C6673","#CFD8DC","#424A52","#2D3338","#707C8A","#FFFFFF","#262D33","#78909C","#3B454F","#252B32","#ECEFF1","#D32F2F","#8E0000","#FF8A80","#B0BEC5","#121417"]},
    {"name": "ГРАФИТ", "sub": "МАТОВЫЙ ГРАФИТ", "c": ["#141414","#0A0A0A","#1F1F1F","#121212","#FF7043","#FFAB91","#BDBDBD","#69F0AE","#212121","#141414","#424242","#2B2B2B","#4F4F4F","#FFCCBC","#383838","#242424","#616161","#FAFAFA","#2E211D","#FF5722","#4A322B","#2E1E1A","#FFCCBC","#D32F2F","#8E0000","#FF8A80","#FF7043","#141414"]},
    {"name": "НОЧЬ", "sub": "НОЧНОЙ OLED КИНОТЕАТР", "c": ["#000000","#000000","#080A0E","#000000","#2E3748","#E0E6ED","#788596","#00E676","#0A0C10","#050608","#1E2430","#10141C","#222A38","#90CAF9","#181E29","#10141C","#2F3A4D","#ECEFF1","#121822","#2C3E50","#1D2736","#121822","#82B1FF","#B71C1C","#7F0000","#E57373","#2E3748","#FFFFFF"]}
]

def make_skin_icon(c: list) -> QIcon:
    bg1, bg2, acc1, acc2, ok_col = c[1], c[0], c[4], c[5], c[7]
    ns = "http://" + "www.w3.org/2000/svg"
    svg = (
        f"<svg xmlns=\"{ns}\" viewBox=\"0 0 256 256\">"
        f"<defs><linearGradient id=\"g\" x1=\"0%\" y1=\"0%\" x2=\"100%\" y2=\"100%\">"
        f"<stop offset=\"0%\" stop-color=\"{acc1}\"/><stop offset=\"50%\" stop-color=\"{acc2}\"/><stop offset=\"100%\" stop-color=\"{ok_col}\"/>"
        f"</linearGradient></defs>"
        f"<rect x=\"14\" y=\"14\" width=\"228\" height=\"228\" rx=\"54\" fill=\"{bg2}\" stroke=\"url(#g)\" stroke-width=\"6\"/>"
        f"<rect x=\"28\" y=\"28\" width=\"200\" height=\"200\" rx=\"42\" fill=\"{bg1}\" stroke=\"{acc1}\" stroke-opacity=\"0.25\" stroke-width=\"2\"/>"
        f"<g fill=\"none\" stroke=\"url(#g)\" stroke-width=\"10\" stroke-linecap=\"round\">"
        f"<path d=\"M 64 98 L 64 74 Q 64 64 74 64 L 98 64\"/>"
        f"<path d=\"M 158 64 L 182 64 Q 192 64 192 74 L 192 98\"/>"
        f"<path d=\"M 64 158 L 64 182 Q 64 192 74 192 L 98 192\"/>"
        f"<path d=\"M 158 192 L 182 192 Q 192 192 192 182 L 192 158\"/>"
        f"</g>"
        f"<rect x=\"86\" y=\"86\" width=\"34\" height=\"34\" rx=\"8\" fill=\"{acc1}\" fill-opacity=\"0.25\" stroke=\"{acc1}\" stroke-width=\"4\"/>"
        f"<rect x=\"97\" y=\"97\" width=\"12\" height=\"12\" rx=\"3\" fill=\"{acc1}\"/>"
        f"<rect x=\"136\" y=\"86\" width=\"34\" height=\"34\" rx=\"8\" fill=\"{ok_col}\" fill-opacity=\"0.25\" stroke=\"{ok_col}\" stroke-width=\"4\"/>"
        f"<rect x=\"147\" y=\"97\" width=\"12\" height=\"12\" rx=\"3\" fill=\"{ok_col}\"/>"
        f"<rect x=\"86\" y=\"136\" width=\"34\" height=\"34\" rx=\"8\" fill=\"{acc2}\" fill-opacity=\"0.25\" stroke=\"{acc2}\" stroke-width=\"4\"/>"
        f"<rect x=\"97\" y=\"147\" width=\"12\" height=\"12\" rx=\"3\" fill=\"{acc2}\"/>"
        f"<path d=\"M 138 152 A 22 22 0 0 1 160 130\" fill=\"none\" stroke=\"{acc1}\" stroke-width=\"5\" stroke-linecap=\"round\"/>"
        f"<path d=\"M 149 162 A 14 14 0 0 1 163 148\" fill=\"none\" stroke=\"{ok_col}\" stroke-width=\"5\" stroke-linecap=\"round\"/>"
        f"<circle cx=\"164\" cy=\"164\" r=\"5\" fill=\"{acc2}\"/>"
        f"<rect x=\"46\" y=\"125\" width=\"164\" height=\"6\" rx=\"3\" fill=\"url(#g)\"/>"
        f"</svg>"
    )
    pix = QPixmap()
    pix.loadFromData(QByteArray(svg.encode("utf-8")), "SVG")
    return QIcon(pix)

class AdbWorker(QObject):
    status_changed = Signal(str, str)
    devices_updated = Signal(list)

    def __init__(self, service_name: str, password: str):
        super().__init__()
        self.service_name = service_name
        self.password = password
        self.running = True
        self.paired = set()

    def stop(self):
        self.running = False

    def loop(self):
        subprocess.run(["adb", "start-server"], capture_output=True)
        while self.running:
            try:
                out = subprocess.check_output(["adb", "mdns", "services"], stderr=subprocess.DEVNULL, text=True, timeout=3)
                for line in out.splitlines():
                    parts = line.split()
                    if len(parts) >= 3 and "_adb-tls-pairing._tcp" in line:
                        srv_found, ep = parts[0], parts[-1]
                        if ep not in self.paired and (self.service_name in srv_found or srv_found.startswith("studio-")):
                            self.status_changed.emit(f"Найдено устройство {ep}, сопрягаем...", "#38BDF8")
                            res = subprocess.run(["adb", "pair", ep, self.password], capture_output=True, text=True, timeout=6)
                            if res.returncode == 0:
                                self.paired.add(ep)
                                self.status_changed.emit(f"Успешно сопряжено: {ep}", "#10B981")
                            else:
                                err = (res.stderr or res.stdout).strip()
                                self.status_changed.emit(f"Ошибка pair: {err}", "#EF4444")
                devs = subprocess.check_output(["adb", "devices"], stderr=subprocess.DEVNULL, text=True, timeout=3)
                if not any(l.strip() and l.split()[-1] == "device" for l in devs.splitlines()[1:]):
                    for line in out.splitlines():
                        parts = line.split()
                        if len(parts) >= 3 and "_adb-tls-connect._tcp" in line and self.paired:
                            subprocess.run(["adb", "connect", parts[-1]], capture_output=True, text=True, timeout=4)
                            break
                    devs = subprocess.check_output(["adb", "devices"], stderr=subprocess.DEVNULL, text=True, timeout=3)
                connected = [l.split()[0] for l in devs.splitlines()[1:] if l.strip() and l.split()[-1] == "device"]
                ip_devs = [d for d in connected if d[0].isdigit()]
                mdns_devs = [d for d in connected if "._adb-tls-connect._tcp" in d]
                if ip_devs and mdns_devs:
                    for m in mdns_devs:
                        subprocess.run(["adb", "disconnect", m], capture_output=True)
                    connected = ip_devs
                self.devices_updated.emit(connected)
            except FileNotFoundError:
                self.status_changed.emit("Ошибка: установите android-tools (adb)", "#EF4444")
            except Exception as e:
                self.status_changed.emit(f"Сбой опроса: {e}", "#EF4444")
            time.sleep(1.0)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ADB QR Connect")
        self.setMinimumSize(380, 560)
        self.resize(460, 660)

        try:
            prev = int(THEME_FILE.read_text().strip()) % len(SKINS)
        except Exception:
            prev = -1
        self.skin_idx = random.choice([i for i in range(len(SKINS)) if i != prev])
        THEME_FILE.write_text(str(self.skin_idx))

        try:
            self.qr_brightness = max(75, min(255, int(BRIGHT_FILE.read_text().strip())))
        except Exception:
            self.qr_brightness = 235

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 18, 24, 20)
        layout.setSpacing(10)

        top_bar = QHBoxLayout()
        self.sub_lbl = QLabel()
        self.skin_btn = QPushButton()
        self.skin_btn.setCursor(Qt.PointingHandCursor)
        self.skin_btn.clicked.connect(self.next_skin)
        top_bar.addWidget(self.sub_lbl)
        top_bar.addStretch()
        top_bar.addWidget(self.skin_btn)
        layout.addLayout(top_bar)

        self.title_lbl = QLabel("ПОДКЛЮЧЕНИЕ ANDROID ПО QR")
        self.title_lbl.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.title_lbl)

        self.hint_lbl = QLabel("На телефоне: Для разработчиков → Отладка по Wi-Fi →\nПодключить устройство с помощью QR-кода")
        self.hint_lbl.setAlignment(Qt.AlignCenter)
        self.hint_lbl.setWordWrap(True)
        layout.addWidget(self.hint_lbl)

        self.qr_frame = QFrame()
        qr_layout = QVBoxLayout(self.qr_frame)
        qr_layout.setContentsMargins(10, 10, 10, 10)
        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignCenter)
        qr_layout.addWidget(self.qr_label)
        layout.addWidget(self.qr_frame, alignment=Qt.AlignCenter)

        bright_row = QHBoxLayout()
        self.bright_lbl = QLabel(f"Яркость QR: {int(self.qr_brightness * 100 / 255)}%")
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(75, 255)
        self.slider.setValue(self.qr_brightness)
        self.slider.setCursor(Qt.PointingHandCursor)
        self.slider.valueChanged.connect(self.on_brightness)
        bright_row.addWidget(self.bright_lbl)
        bright_row.addWidget(self.slider, 1)
        layout.addLayout(bright_row)

        self.status_label = QLabel("Ожидание сканирования QR-кода...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.devices_label = QLabel("Подключённые устройства: нет")
        self.devices_label.setAlignment(Qt.AlignCenter)
        self.devices_label.setWordWrap(True)
        layout.addWidget(self.devices_label)

        row = QHBoxLayout()
        self.b1 = QPushButton("Обновить QR")
        self.b1.setCursor(Qt.PointingHandCursor)
        self.b1.clicked.connect(self.regenerate_qr)
        self.b2 = QPushButton("Отключить все")
        self.b2.setCursor(Qt.PointingHandCursor)
        self.b2.clicked.connect(self.disconnect_all)
        row.addWidget(self.b1)
        row.addWidget(self.b2)
        layout.addLayout(row)

        self.worker = None
        self.base_qimg = None
        self.current_payload = ""
        self.force_quit = False

        self.tray = QSystemTrayIcon(self)
        tray_menu = QMenu()
        act_show = QAction("Показать / Скрыть окно", self)
        act_show.triggered.connect(self.toggle_window)
        act_new = QAction("Обновить QR-код", self)
        act_new.triggered.connect(self.regenerate_qr)
        act_disc = QAction("Отключить все ADB", self)
        act_disc.triggered.connect(self.disconnect_all)
        act_quit = QAction("Выход", self)
        act_quit.triggered.connect(self.quit_app)
        tray_menu.addAction(act_show)
        tray_menu.addAction(act_new)
        tray_menu.addAction(act_disc)
        tray_menu.addSeparator()
        tray_menu.addAction(act_quit)
        self.tray.setContextMenu(tray_menu)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.show()
        self.apply_skin()
        self.regenerate_qr()

    def next_skin(self):
        self.skin_idx = (self.skin_idx + 1) % len(SKINS)
        THEME_FILE.write_text(str(self.skin_idx))
        self.apply_skin()

    def on_brightness(self, val: int):
        self.qr_brightness = val
        BRIGHT_FILE.write_text(str(val))
        self.bright_lbl.setText(f"Яркость QR: {int(val * 100 / 255)}%")
        self.apply_skin()
        if self.current_payload:
            self.build_qr(self.current_payload)

    def apply_skin(self):
        s = SKINS[self.skin_idx]
        c = s["c"]
        bg, accent, accent2, sub_col, ok_col, btn_bg, btn_hov, btn_brd, text_col, err_col = (
            c[0], c[4], c[5], c[6], c[7], c[8], c[10], c[12], c[17], c[23]
        )
        v = self.qr_brightness
        qr_bg = f"rgb({v},{v},{v})"
        self.setStyleSheet(
            f"QMainWindow{{background-color:{bg};}}"
            f"QLabel{{color:{text_col};font-family:sans-serif;}}"
            f"QPushButton{{background-color:{btn_bg};color:{text_col};border:1px solid {btn_brd};border-radius:8px;padding:9px 14px;font-size:13px;font-weight:bold;}}"
            f"QPushButton:hover{{background-color:{btn_hov};border-color:{accent};}}"
            f"QSlider::groove:horizontal{{height:6px;background:{btn_bg};border-radius:3px;}}"
            f"QSlider::handle:horizontal{{background:{accent};width:16px;height:16px;margin:-5px 0;border-radius:8px;}}"
        )
        ic = make_skin_icon(c)
        self.setWindowIcon(ic)
        if hasattr(self, "tray"):
            self.tray.setIcon(ic)
        self.sub_lbl.setText(s["sub"])
        self.sub_lbl.setStyleSheet(f"color:{accent2};font-size:11px;font-weight:bold;letter-spacing:1px;")
        self.skin_btn.setText(f"СКИН: {s['name']}")
        self.title_lbl.setStyleSheet(f"color:{accent};font-size:19px;font-weight:bold;")
        self.hint_lbl.setStyleSheet(f"color:{sub_col};font-size:12px;")
        self.bright_lbl.setStyleSheet(f"color:{sub_col};font-size:12px;font-weight:bold;")
        self.qr_frame.setStyleSheet(f"background-color:{qr_bg};border:3px solid {accent};border-radius:16px;")
        self.devices_label.setStyleSheet(f"color:{sub_col};font-size:12px;")
        self.ok_color = ok_col
        self.warn_color = accent2
        self.err_color = err_col

    def build_qr(self, payload: str):
        v = self.qr_brightness
        qr = qrcode.QRCode(box_size=10, border=4)
        qr.add_data(payload)
        qr.make(fit=True)
        img = qr.make_image(fill_color=(10, 10, 15), back_color=(v, v, v)).convert("RGB")
        raw = img.tobytes("raw", "RGB")
        self.base_qimg = QImage(raw, img.size[0], img.size[1], img.size[0] * 3, QImage.Format_RGB888).copy()
        self.update_scaled_qr()

    def update_scaled_qr(self):
        if self.base_qimg is None:
            return
        side = max(210, min(self.width() - 90, self.height() - 310))
        pix = QPixmap.fromImage(self.base_qimg).scaled(side, side, Qt.KeepAspectRatio, Qt.FastTransformation)
        self.qr_label.setPixmap(pix)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_scaled_qr()

    def regenerate_qr(self):
        if self.worker:
            self.worker.stop()
        srv = f"studio-{secrets.token_hex(5)}"
        pwd = secrets.token_hex(6)
        self.current_payload = f"WIFI:T:ADB;S:{srv};P:{pwd};;"
        self.build_qr(self.current_payload)
        self.status_label.setText("Ожидание сканирования QR-кода...")
        self.status_label.setStyleSheet(f"font-size:13px;color:{self.warn_color};font-weight:bold;")
        self.worker = AdbWorker(srv, pwd)
        self.worker.status_changed.connect(self.on_status)
        self.worker.devices_updated.connect(self.on_devices)
        threading.Thread(target=self.worker.loop, daemon=True).start()

    def on_status(self, text: str, color: str):
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"font-size:13px;color:{color};font-weight:bold;")

    def on_devices(self, devices: list):
        if devices:
            self.devices_label.setText("Подключено: " + ", ".join(devices))
            self.status_label.setText("Телефон готов к работе по ADB!")
            self.status_label.setStyleSheet(f"font-size:13px;color:{self.ok_color};font-weight:bold;")
        else:
            self.devices_label.setText("Подключённые устройства: нет")

    def disconnect_all(self):
        subprocess.run(["adb", "disconnect"], capture_output=True)
        self.on_status("Все ADB-сессии отключены", self.warn_color)

    def toggle_window(self):
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self.showNormal()
            self.raise_()
            self.activateWindow()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.toggle_window()

    def quit_app(self):
        self.force_quit = True
        if self.worker:
            self.worker.stop()
        self.tray.hide()
        QApplication.quit()

    def closeEvent(self, event):
        if not self.force_quit and self.tray.isVisible():
            event.ignore()
            self.hide()
            self.tray.showMessage("ADB QR Connect", "Приложение свёрнуто в системный трей", self.windowIcon(), 2000)
            return
        if self.worker:
            self.worker.stop()
        event.accept()

if __name__ == "__main__":
    lock_fd = open(DATA_DIR / "instance.lock", "w")
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sock = QLocalSocket()
        sock.connectToServer("adb-qr-ipc")
        sock.waitForConnected(500)
        sys.exit(0)

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    win = MainWindow()

    QLocalServer.removeServer("adb-qr-ipc")
    ipc = QLocalServer()
    ipc.listen("adb-qr-ipc")
    ipc.newConnection.connect(lambda: (ipc.nextPendingConnection(), win.showNormal(), win.raise_(), win.activateWindow()))

    win.show()
    sys.exit(app.exec())
