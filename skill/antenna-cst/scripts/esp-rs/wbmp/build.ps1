# Build (and optionally flash) the wbmp firmware.
#   .\build.ps1                 build
#   .\build.ps1 -Flash          build + flash via CH343 (COM8) + serial monitor
#   .\build.ps1 -Flash -Port COM5
#   .\build.ps1 -Ota            build + target\wbmp-ota.bin for the web "update probe" button
#   .\build.ps1 -ResetWifi      ask for Wi-Fi credentials again
param([switch]$Flash, [switch]$Ota, [string]$Port = 'COM8', [switch]$ResetWifi)
$ErrorActionPreference = 'Stop'

$cfg = Join-Path $PSScriptRoot 'wifi.local.ps1'
if ($ResetWifi -and (Test-Path $cfg)) { Remove-Item $cfg }
if (-not (Test-Path $cfg)) {
    $ssid = Read-Host 'Wi-Fi SSID (2.4 GHz)'
    $sec = Read-Host 'Wi-Fi password (Enter = open network)' -AsSecureString
    $bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)
    $pass = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr)
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
    "`$env:WIFI_SSID = '$($ssid -replace "'", "''")'`r`n`$env:WIFI_PASS = '$($pass -replace "'", "''")'" |
        Set-Content -Encoding utf8 $cfg
    Write-Host "saved to $cfg (not tracked by git)"
}
. $cfg

$env:CARGO_HOME = 'C:\rust\cargo'
$env:RUSTUP_HOME = 'C:\rust\rustup'
. C:\rust\export-esp.ps1
$env:Path = "C:\rust\cargo\bin;$env:Path"

Push-Location $PSScriptRoot
try {
    cargo build --release
    if ($LASTEXITCODE -ne 0) { throw 'build failed' }
    $elf = 'target\xtensa-esp32s3-none-elf\release\wbmp'
    if ($Ota) {
        espflash save-image --chip esp32s3 $elf target\wbmp-ota.bin
        if ($LASTEXITCODE -ne 0) { throw 'save-image failed' }
        Write-Host "OTA image: $PSScriptRoot\target\wbmp-ota.bin (upload it on the probe's web page)"
    }
    if ($Flash) {
        # USB flashing (first time / recovery): two-slot partition table, reset OTA state.
        espflash flash --chip esp32s3 --port $Port -B 460800 --partition-table partitions.csv --erase-parts otadata --monitor $elf
    }
} finally { Pop-Location }
