---
name: bluepill-f103c6
description: "Блюпилл пользователя на деле STM32F103C6 (32К флеш/10К ОЗУ), прошивка через ST-Link V2 и CubeProgrammer CLI"
metadata:
  node_type: memory
  type: project
  originSessionId: 9fc6637e-dd4e-40d3-ae52-f15e99028ade
  modified: 2026-09-30T16:23:46.879Z
---

Блюпилл с маркировкой «F103C8T6» — на деле F103C6 (проверено 2026-09-30): DevID 0x412, регистр размера 32 КБ, чтение 0x08008000 даёт BusFault, ОЗУ до 0x20002800. Цели собирать под 32К/10К.

ST-Link V2 (FW V2J45S7): CubeProgrammer работает (connect mode=UR), а ST-LINK_gdbserver требует обновить прошивку — без согласия не обновлять. `-s addr` для кода в ОЗУ вешает ядро; запускать через `-halt -coreReg R13=.. PC=.. XPSR=0x01000000 -run`.
Инструменты: C:\ST\STM32CubeCLT_1.21.0 (arm-none-eabi-gcc, STM32_Programmer_CLI). Связано: [[wbmp-probe]].
