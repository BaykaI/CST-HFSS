# Вернуть Meshtastic из бэкапа (последний файл в C:\ST\tmp).
$cli = "C:\ST\STM32CubeCLT_1.21.0\STM32CubeProgrammer\bin\STM32_Programmer_CLI.exe"
$bak = Get-ChildItem "C:\ST\tmp\wioe5_meshtastic_*.bin" | Sort-Object LastWriteTime | Select-Object -Last 1
Write-Host "Restore <- $($bak.FullName)"
& $cli -c port=SWD mode=UR -d $bak.FullName 0x08000000 -v -rst
