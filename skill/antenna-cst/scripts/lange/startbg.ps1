param([string]$script, [string]$arglist, [string]$log)
# Запуск долгого расчёта отдельным процессом (не привязан к сеансу инструмента): python -u <script> <args> > runs\<log>
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
$p = Start-Process -FilePath $py -ArgumentList ("-u " + $script + " " + $arglist) -WorkingDirectory "C:\WORK\lange" `
    -WindowStyle Hidden -RedirectStandardOutput ("C:\WORK\lange\runs\" + $log + ".log") `
    -RedirectStandardError ("C:\WORK\lange\runs\" + $log + ".err") -PassThru
$p.Id | Out-File -Encoding ascii ("C:\WORK\lange\runs\" + $log + ".pid")
Write-Output ("pid " + $p.Id)
