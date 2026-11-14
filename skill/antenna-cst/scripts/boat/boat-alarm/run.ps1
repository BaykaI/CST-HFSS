# Сборка, прошивка через ST-Link (CubeProgrammer) и лог по RTT (probe-rs attach).
$env:PATH = "C:\rust\cargo\bin;" + $env:PATH
$env:RUSTUP_HOME = "C:\rust\rustup"; $env:CARGO_HOME = "C:\rust\cargo"
$cli = "C:\ST\STM32CubeCLT_1.21.0\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe"
$objcopy = "C:\ST\STM32CubeCLT_1.21.0\GNU-tools-for-STM32\bin\arm-none-eabi-objcopy.exe"
$elf = "target\thumbv7em-none-eabi\release\boat-alarm"
Set-Location $PSScriptRoot
cargo build --release
if ($LASTEXITCODE -ne 0) { exit 1 }
& $objcopy -O binary $elf boat-alarm.bin
& $cli -c port=SWD mode=UR -d "$PSScriptRoot\boat-alarm.bin" 0x08000000 -rst
Start-Sleep -Seconds 2
probe-rs attach --chip STM32WLE5JCIx $elf
