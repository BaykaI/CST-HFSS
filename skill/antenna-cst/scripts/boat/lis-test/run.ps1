# Сборка, прошивка Wio-E5 mini через ST-Link (CubeProgrammer) и лог по RTT (probe-rs attach).
# probe-rs run на этом ST-Link/проводах сыпется ошибками SWD AP, поэтому пишем CubeProgrammer-ом.
$env:PATH = "C:\rust\cargo\bin;" + $env:PATH
$env:RUSTUP_HOME = "C:\rust\rustup"; $env:CARGO_HOME = "C:\rust\cargo"
$cli = "C:\ST\STM32CubeCLT_1.21.0\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe"
$objcopy = "C:\ST\STM32CubeCLT_1.21.0\GNU-tools-for-STM32\bin\arm-none-eabi-objcopy.exe"
$elf = "target\thumbv7em-none-eabi\release\lis-test"
Set-Location $PSScriptRoot
if (-not (Get-ChildItem "C:\ST\tmp\wioe5_meshtastic_*.bin" -ErrorAction SilentlyContinue)) {
    $bak = "C:\ST\tmp\wioe5_meshtastic_" + (Get-Date -Format "yyyy-MM-dd_HHmm") + ".bin"
    if (-not (Test-Path "C:\ST\tmp")) { New-Item -ItemType Directory "C:\ST\tmp" | Out-Null }
    Write-Host "Backup -> $bak"
    & $cli -c port=SWD mode=UR -r 0x08000000 0x40000 $bak
    if ($LASTEXITCODE -ne 0) { Write-Host "Backup failed, stop."; exit 1 }
}
cargo build --release
if ($LASTEXITCODE -ne 0) { exit 1 }
& $objcopy -O binary $elf lis-test.bin
& $cli -c port=SWD mode=UR -d "$PSScriptRoot\lis-test.bin" 0x08000000 -rst
Start-Sleep -Seconds 2
probe-rs attach --chip STM32WLE5JCIx $elf
