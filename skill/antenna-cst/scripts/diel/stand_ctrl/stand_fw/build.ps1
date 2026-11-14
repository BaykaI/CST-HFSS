# Сборка и прошивка блока управления стендом (ESP32-C3).
#   .\build.ps1            - сборка + образ stand_fw_merged.bin (прошивать с адреса 0x0)
#   .\build.ps1 -Flash     - сборка и прошивка по USB (порт определяется сам или -Port COMx)
param([switch]$Flash, [string]$Port = "")
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
cargo build --release
$elf = "target\riscv32imc-unknown-none-elf\release\stand_fw"
espflash save-image --chip esp32c3 --merge $elf stand_fw_merged.bin
if ($Flash) {
    if ($Port) { espflash flash --chip esp32c3 --port $Port $elf } else { espflash flash --chip esp32c3 $elf }
}
