---
name: wbmp-probe
description: "wbmp — self-written wireless BMP-style SWD probe on ESP32-S3 (Rust), status and hardware quirks"
metadata:
  node_type: memory
  type: project
  originSessionId: c8c9277f-c3fd-4abe-8585-198746a7696d
  modified: 2026-10-01T14:30:00.000Z
---

C:\WORK\esp-rs\wbmp: esp-hal/embassy firmware = GDB RSP server on TCP :2345 (+UDP :2346 discovery), bit-bang SWD, user-chosen pinout (straight 4-wire cable to Blue Pill SWD header, DevKitC-1 right header bottom): G=GND, GPIO19=SWCLK, GPIO20=SWDIO, GPIO21=target 3V3 sense (input only), GPIO6=NRST optional. GPIO19/20 are native USB D-/D+, detached from USB-Serial-JTAG in firmware -> ESP 'USB' connector unusable, use 'UART' (COM8). STM32 flash drivers F0/F1/F3, F2/F4/F7, G0/G4/L4/WB/WL. Web UI http://192.168.0.63/ (web/index.html, src/http.rs): status, flash .elf/.hex/.bin from a phone (streamed, CRC verify), reset, mass erase, probe self-update (OTA), memory viewer (GET /api/read?addr&len streams raw bytes without halting; page shows hex/ASCII 8/16/32-bit, paging, goto, save .bin/.hex), verify file vs memory, live write to RAM/peripherals (POST /api/write, refuses flash/OB), F0/F1/F3 option bytes editor (GET/POST /api/optbytes: RDP/USER/Data/WRP, with confirms; tested Data+WRP write and restore on F103). OTA: partitions.csv with ota_0/ota_1 (first USB flash: build.ps1 -Flash uses --partition-table + --erase-parts otadata); updates: build.ps1 -Ota -> target\wbmp-ota.bin, then web button or `wbmp.py ota`. Host tool host\wbmp.py (flash/info/erase/reset/read/mon; discovery falls back to TCP /24 scan because Windows firewall eats UDP replies). build.ps1 reads Wi-Fi creds from gitignored wifi.local.ps1. Probe: http://wbmp.local (192.168.0.63) on user's 2.4 GHz home Wi-Fi (PC itself is wired, no Wi-Fi adapter). Git: local repo C:\WORK\esp-rs\wbmp, no remote (5 commits by 2026-09-30).

QoL added 2026-09-30: Wi-Fi networks saved in nvs sector 0x9000 and edited on the page (config.rs); fallback AP wbmp-setup / pass wbmp-setup at 192.168.4.1 with own DHCP + captive DNS (netsvc.rs, untested live - PC has no Wi-Fi); mDNS; WS2812 status LED on GPIO38+48 (not visually verified); auto connect-under-reset (NRST wire currently NOT connected - nrst_test says so); UART bridge GPIO17 TX/GPIO18 RX + TCP :2347 (not wired yet); RTT over SWD; live variables from ELF symbols; recent files in IndexedDB; last web-flashed image stored in ESP flash 0x810000 and re-flashed by BOOT button (GPIO0) or /api/store/flash; wbmp.py watch; settings (SWD speed/drive/swap, baud) persisted. Test target program: test-images/bluepill-console.elf (TICKS, PHASE, USART1, RTT).

Verified 2026-09-30 on WeAct BluePill Plus (STM32F103C8, dev 0x410): read 43 KB/s, erase/write/CRC verify OK, reset, halt, HW breakpoints. Original firmware backup: wbmp\backup\bluepill_orig_64k.bin. Test blink: C:\WORK\esp-rs\bluepill-blink (PC13).

2026-10-01: web debugger card (/api/dbg: halt/step/run/reset, regs, FPB breakpoints, HardFault analysis CFSR/HFSR/MMFAR/BFAR, exception frame). Frame bug fixed: cortex-m-rt HardFault handler does `push {r7, lr}` so the frame is at MSP+8; gdb.rs locate_exception_frame scans for pushed EXC_RETURN copies and validates (xPSR.T, even pc in code); stack probed in 8-word steps because reading past RAM end (0x20005000 on F103C8) faults the whole block read. SWO (item 8) implemented: GPIO16 = UART2 RX from target TRACESWO (PB3), src/swo.rs sets TRCENA/DBGMCU TRACE_IOEN/TPIU NRZ/ITM on the target, decodes ITM; API POST /api/swo?on&baud&cpu, /api/term?ch=swo, `monitor swo <baud> <cpu_hz>`; verified on F103 with PB3->GPIO16 wire at 115200..4M baud, no gaps. bluepill-console test image mirrors output to ITM port 0 (sources C:\WORK\esp-rs\bluepill-console). Git identity not set globally: commit with -c user.name=wbmp -c user.email=1882727@gmail.com. Serial mode (item 9) done 2026-10-01: probe powered from target 3.3 V, flag serial_mode in NVS, radio never started, CRC compare -> flash stored image, LED result, BOOT 3 s exits (BOOT at power-up = ESP ROM download mode, unusable); POST /api/serial/run = same step over Wi-Fi; power-up path not yet tested by hand. Batch image must be stored via web flash, GDB flash does not update the store. Plan next: 10 serial numbers, 11 RDP after flash, 12 page password, 13 probe list, 14 Telegram, 15 flash by URL, 17 target power switch, 18 INA219.

RFC 2217 COM-over-Wi-Fi on :2217 added 2026-10-01 (protocol verified with pyserial; target UART data not yet, wires PA9->GPIO18 / PA10<-GPIO17 not connected). OTA trial + RTC watchdog rollback verified with a deliberately panicking image.

2026-10-01 evening: COM DTR/RTS -> NRST(GPIO6)/BOOT0(GPIO7) modes, stack high-water mark on status card, SWO PC-sampling profiler, target power switch GPIO15 + INA219 (I2C SDA4/SCL5) - all built and deployed; DTR/RTS and profiler await target wiring, power hardware absent. Page password dropped by user. Pinout + own-board advice in wbmp/HARDWARE.md.

**Why/How to apply (quirks):**
- Core-0 stack is only ~24 KB and runs all embassy tasks. `StaticCell::init(big_value)` builds the value on main's stack frame first (made it 17.9 KB) -> OTA-confirm flash write overflowed it ("write to the stack guard value on ProCpu"). Use ConstStaticCell for big buffers; check main frame via `entry a1, N` in disassembly after big changes.
- Probe USB: connector UART = CH343 = COM8. COM4 (CP210x) is another user device, opened by another program - do not touch.
- GDB server must release the target on disconnect: wbmp.py without --host discovers the probe by TCP-scanning :2345, which used to attach+halt the core on every host command (looked like dead SWO/RTT). Use --host 192.168.0.63 in scripts anyway. CortexM::detach keeps TRCENA while SWO is on.
- esp-hal 1.2: UartRx/UartTx::apply_config do NOT change baud (FIFO only); keep the whole Uart and call Uart::apply_config.
- F0/F1/F3 flashing uses a 32-byte Thumb-1 RAM loader (stm32.rs F1_STUB) with 2x1 KiB double buffers at 0x20000080/0x20000480: 64 KiB total 10.5 s -> 2.6 s (write 29 KB/s, flash-bound). Full-flash images use mass erase. HTTP has 3 worker sockets (single socket refused requests while closing).
- After SYSRESETREQ on F103 a full SWD reconnect is needed (cached CSW/SELECT go stale).
- The user's old Blue Pill firmware disables SWD at boot -> use NRST wire + scan, or BOOT0.
- `monitor lines` SWDIO check is unreliable on F103 (ESP pull-down ~ STM32 pull-up); `connect_rst` still flaky.
- This DevKit's supply is marginal: brown-out reset loop (rst:0xf) at radio init on a single USB cable. Fix in firmware: CPU 160 MHz, TX power 44 (11 dBm), and brown-out *reset* disabled in main (LPWR brown_out rst_ena/ana_rst_en cleared). Working earlier with two cables (UART+USB) was just double power.
- SWD speed: with 5 mA drive all delays 0..6 verified (0 = ~4.9 MHz, 136 KB/s read); probe default delay 2 (~3.4 MHz); host tool no longer overrides unless --speed given.
- SWD pins MUST use 5 mA drive (default now). 20/40 mA rings on the jumper cable -> deterministic garbage (NoAck(5)) that looks like a stuck target; `monitor drive/raw/pads/esp_regs` exist for diagnosing.
- The Bash tool strips one level of backslashes inside quoted heredocs: write Rust/JS/MD patches with Write tool + python file, or build backslashes with chr(92); otherwise\b silently becomes backspace.
- Project files are CRLF: python patches must normalise 

 -> 
, patch, and write back CRLF; also `\b` in non-raw paths becomes backspace. `/api/read` on a halted target used to reconnect SWD and break the debug session (fixed: skips connect() when attached).
- Python-written Rust/JS edits: in non-raw ''' strings 

 turns into real CR/LF -> 'bare CR not allowed'. Write edit scripts with raw strings or via files. PowerShell 5 Set-Content utf8 adds a BOM (bad for git -F).
