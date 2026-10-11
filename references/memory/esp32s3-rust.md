---
name: esp32s3-rust
description: ESP32-S3 N16R8 board (COM8 CH343 / native USB) and Rust esp-rs toolchain installed in C:\rust; pitfalls
metadata:
  node_type: memory
  type: project
  originSessionId: c8c9277f-c3fd-4abe-8585-198746a7696d
  modified: 2026-09-30T11:41:35.502Z
---

Board: ESP32-S3 WROOM-1 N16R8 (16MB flash, 8MB octal PSRAM), MAC b8:1f:3f:bb:06:a4. CH343 UART = COM8 (flash here); native USB changes COM number with firmware (COM9 in IDF demo, COM11 under MicroPython). COM7 = separate STM32 VCP board.

Rust (installed 2026-09-30): CARGO_HOME=C:\rust\cargo, RUSTUP_HOME=C:\rust\rustup (user env vars; profile path has Cyrillic). Per shell: `. C:\rust\export-esp.ps1`. Tools: espup, espflash, esp-generate, ldproxy, probe-rs, cargo-binstall. VS 2022 BuildTools (VCTools) installed — required because `esp` toolchain host is msvc. Projects: C:\WORK\esp-rs (hello = esp-hal 1.2.2 no_std, works).

**Why:** espup 0.18 by default pulled prerelease GCC esp-16.2.0_20260914 (ld 2.47) → "linker script file memory.x appears multiple times".
**How to apply:** reinstall with `espup install -c 16.1.0_20260609` (stable, ld 2.46) or newer non-prerelease; check github espressif/crosstool-NG releases.
