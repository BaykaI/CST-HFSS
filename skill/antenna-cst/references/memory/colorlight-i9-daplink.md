---
name: colorlight-i9-daplink
description: "Colorlight i9 (ECP5 LFE5U-45F) на плате расширения MuseLab — своя прошивка встроенного DAPLink с CMSIS-DAP v2 bulk и JTAG, как шить и что сломано в сторонних сборках"
metadata:
  node_type: memory
  type: project
  originSessionId: 0ac5bf02-e14d-4cca-82ff-47028196dc86
  modified: 2026-10-21T13:06:48.391Z
---

Плата для проекта DPAA (ЦАФАР на микрофонах): модуль Colorlight i9 v7.2 (LFE5U-45F-6BG381C, IDCODE 0x41112043) на плате расширения wuxx/MuseLab i5-i9-extboard. Программатор — встроенный DAPLink на Geehy APM32F103CBT6 (128 КБ), USB-C платы.

**Собрано 21.10.2026:** собственная прошивка интерфейса DAPLink `C:\WORK\daplink_build\colorlight_i9_daplink_if_bulk_jtag.bin` (исходники и venv там же, DAPLink main + правки IO_Config.h/DAP_config.h). Особенности платы: подтяжка D+ 1,5 кОм управляется PB15 (USB_ENUM) — любая прошивка, не поднимающая PB15, не видна на USB вовсе; JTAG к ECP5: TCK PB13, TMS PB14 (+PB12 вход через 100 Ом), TDI PB8, TDO PB9; «кнопка» загрузчика — PB0 (вывод 18 LQFP48). Загрузчик заводской 0254 (MuseLab) остался, интерфейс пишется по SWD с 0x0800C000. Сборки nanoDAP (if_bulk 2020, 0258 2024) и «flash_image_20220122» из репозитория Colorlight на этой плате не работают/равны заводской.

**Прошивка по SWD:** выводы 34 SWDIO, 37 SWCLK, GND с гребёнки; ST-Link V2-1 + `probe-rs download --probe 0483:3752 --chip STM32F103CB --protocol swd --speed 1000 --binary-format bin --base-address 0x0800C000 --verify файл.bin`. Иглами контакт ненадёжен — лучше припаять. ST-Link виснет, если он подпитан через провода от запитанной платы: снять все провода и передёрнуть USB. Не запускать CubeProgrammer с WinUSB-драйвером (DEV_CONNECT_ERR). probe-rs ждёт выбора пробника, если DAPLink тоже виден — всегда указывать `--probe`.

**Результат:** интерфейс «CMSIS-DAP v2» FF/00/00 bulk, OpenOCD `-f interface/cmsis-dap.cfg -c "cmsis-dap backend usb_bulk" -c "cmsis-dap vid_pid 0x0d28 0x0204" -c "transport select jtag"` видит ECP5; SVF blink_45f (2,1 МБ) грузится за 11 с. openFPGALoader 1.2.0 (OSS CAD Suite C:	ools\oss-cad-suite) на Windows падал в bulk-режиме на libusb_dev_mem_alloc — заглушка импорта в exe пропатчена (возвращает 1, оригинал openFPGALoader.exe.orig), detect работает, но загрузка ~5 мин/МБ — для прошивки не годится. Штатный путь: `C:\WORK\colorlight_i9\i9prog.cmd файл.bit|.svf` (OpenOCD pld/svf, .bit 1 МБ за 11,5 с). Демо-битстримы в C:\WORK\colorlight_i9. MSD/HID в своей сборке отключены (нет DETAILS.TXT) — это нормально.

**DPAA на железе (21.10.2026):** репозиторий склонирован в C:\Git\DPAA (venv там же), LPF colorlight_i9_dpaa.lpf заполнен по реальным гребёнкам 2×15 (не PMOD!): P2 — TXD/BCLK/LRCLK/MON_SD, P3 — MIC/CAL/BTN/ESP, P5 к.15/16 — UART DAPLink (usb_rx H18, usb_tx J17); таблица gateware/i9_extboard_pins.json, раздел в docs/hardware/pinout.md. Сборка `make BOARD=i9` в Git Bash с PATH на oss-cad-suite bin+lib (там python3) и make из winget — 1 мин, 60,7 МГц; загрузка i9prog.cmd 4 с; `tools/dpaa_ctl.py --port COM15 id` → 0xDAA001. Правки в репозитории не закоммичены.

**Why:** вся история заняла день; без этих заметок легко повторить тупики (чужие прошивки, иглы, зависший ST-Link).

**How to apply:** для перепрошивки DAPLink — только своя сборка и SWD; для прошивки ПЛИС — OpenOCD по bulk или пропатченный openFPGALoader. Связано с [[cst-python-pitfalls]] по духу: сначала проверить железо (PB15), потом софт.
