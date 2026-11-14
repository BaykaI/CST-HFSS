# Supported targets

All Cortex-M targets get SWD memory access, GDB debugging (halt/step/registers,
hardware breakpoints), the memory viewer, live variables and RTT. The table is
about **flash programming**.

Status: **verified** = run on real silicon; **untested** = written from the
reference manual, never run on hardware yet. Please report results.

| Vendor | Family | Driver | Status |
|---|---|---|---|
| ST | STM32F0 / F1 / F3 (+ GD32F1, CKS32, APM32, CH32F1 clones) | FPEC, RAM loader, option bytes | **verified** (STM32F103C8) |
| ST | STM32F2 / F4 / F7 | sectors, x32 | untested |
| ST | STM32G0 / G4 / C0 / L4 / WB / WL | pages, double word, dual bank | untested |
| ST | STM32L0 / L1 | NVM (PECR), word | untested |
| ST | STM32H74x/75x, H72x/73x | 128 KiB sectors, 256-bit words, 2 banks | untested |
| ST | STM32U5 / L5 | non-secure regs, quad/double word | untested (TrustZone off) |
| ST | STM32H5 | non-secure regs, 8 KiB sectors | untested (TrustZone off) |
| ST | STM32H7A/B, L4R/S | identified only | no flash driver |
| Nordic | nRF51, nRF52 | NVMC; `monitor nrf_recover` for APPROTECT | untested |
| Microchip | SAMD21 / DA1 / L21 / C21 | NVMCTRL, rows | untested |
| Microchip | SAMD5x / E5x | NVMCTRL, 8 KiB blocks | untested |
| NXP | Kinetis K / KL (FTFA/FTFL/FTFE) | FCCOB commands; `monitor kinetis_unsecure` | untested |
| NXP | LPC8xx / 11xx / 13xx / 17xx / 40xx | ROM IAP, vector checksum | untested |
| Raspberry Pi | RP2040 | multidrop SWD, boot ROM flash functions (2 MiB assumed) | untested |
| TI | TM4C123 / TM4C129 | FMA/FMD/FMC | untested |

Not supported yet (Black Magic Probe has them): EFM32/EFR32, SAM3/SAM4 (EEFC),
RP2350, nRF53/91, Renesas RA, MSP432, AT32/MM32 native IDs, CH32V (RISC-V, no SWD).

Service commands (`python host/wbmp.py mon <cmd>` or GDB `monitor <cmd>`):
`scan`, `info`, `connect_rst`, `nrst_test`, `probe_vendors`, `nrf_recover`,
`kinetis_unsecure`, `erase_mass`, `reset [halt]`, `speed`, `drive`, `vref`, `raw`.
