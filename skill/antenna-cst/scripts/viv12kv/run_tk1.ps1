$d = "C:\WORK\viv12kv"
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
$p = Start-Process -FilePath $py -ArgumentList "$d\td_probe.py", "TD_TK1", "$d\tk1.json", "12000" -WorkingDirectory $d -WindowStyle Hidden -RedirectStandardOutput "$d\logs\TD_TK1.txt" -RedirectStandardError "$d\logs\TD_TK1.err" -PassThru
$p.Id | Out-File "$d\logs\TD_TK1.pid"
