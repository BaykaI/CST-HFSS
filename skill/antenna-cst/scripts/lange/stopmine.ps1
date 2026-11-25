param([string[]]$pidfiles)
# Останавливает СВОИ цепочки расчётов: сначала оболочку цепочки и python, затем его экземпляр CST и потомков, строго по PID.
foreach ($cf in $pidfiles) {
  $f = "C:\WORK\lange\runs\" + $cf
  if (-not (Test-Path $f)) { continue }
  $chain = [int](Get-Content $f)
  $py = @(Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq $chain -and $_.Name -eq 'python.exe' })
  Stop-Process -Id $chain -Force -ErrorAction SilentlyContinue
  foreach ($p in $py) {
    $de = @(Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq $p.ProcessId -and $_.Name -like 'CST DESIGN*' })
    $kids = @(); foreach ($d in $de) { $kids += @(Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq $d.ProcessId }) }
    $grand = @(); foreach ($k in $kids) { $grand += @(Get-CimInstance Win32_Process | Where-Object { $_.ParentProcessId -eq $k.ProcessId }) }
    Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 1
    foreach ($d in $de) { Stop-Process -Id $d.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("закрыт DE " + $d.ProcessId) }
    foreach ($k in ($kids + $grand)) { Stop-Process -Id $k.ProcessId -Force -ErrorAction SilentlyContinue; Write-Output ("закрыт " + $k.ProcessId + " " + $k.Name) }
    Remove-Item ("C:\WORK\lange\_my_cst_pid_" + $p.ProcessId + ".txt") -ErrorAction SilentlyContinue
  }
}
Get-ChildItem C:\WORK\lange\runs -Recurse -Filter *.lok -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
