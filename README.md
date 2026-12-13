<div align="center">
  <img src="store-assets/icon_512.png" width="128" height="128" alt="ADB QR Connect Logo">
  <h1>ADB QR Connect</h1>
  <p align="center">
    <a href="https://github.com/DolphinPS2/adb-qr/releases/download/v1.0.30/adb-qr-1.0.0-linux.run"><img src="https://img.shields.io/badge/Download-Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black" alt="Download Linux"/></a>
    <a href="https://github.com/DolphinPS2/adb-qr/releases/tag/v1.0.30#user-content-assets-list"><img src="https://img.shields.io/badge/All-Releases-2ea44f?style=for-the-badge&logo=github&logoColor=white" alt="All Releases"/></a>
  </p>
  <p>Графическая утилита для Linux для мгновенного подключения Android по Wi-Fi через QR-код (без ввода IP-адресов и 6-значных кодов).</p>
</div>

---

## Возможности
- **Подключение в 1 сканирование:** автоматический поиск по mDNS, сопряжение (`adb pair`) и подключение (`adb connect`).
- **Антиблик-регулировка:** плавный ползунок яркости фона QR-кода, чтобы камера телефона не слепла от монитора.
- **Автомасштабирование:** свободное изменение размера окна с сохранением идеальной чёткости QR-кода для сканирования с большого расстояния.
- **12 премиальных тем (скинов):** случайный выбор темы при запуске с динамической перерисовкой иконки окна.

## Быстрая установка

### CachyOS / Arch Linux
```bash
sudo pacman -U adb-qr-*.pkg.tar.zst
```

### Ubuntu / Debian / Linux Mint
```bash
sudo apt install ./adb-qr_*_all.deb
```

### Универсальный установщик (любой дистрибутив)
```bash
chmod +x adb-qr-*-linux.run && ./adb-qr-*-linux.run
```

## Использование
1. Запустите **ADB QR Connect** из меню приложений или командой `adb-qr`.
2. На смартфоне откройте **Настройки → Для разработчиков → Отладка по Wi-Fi → Подключить устройство с помощью QR-кода**.
3. Наведите камеру на QR-код в окне программы.
