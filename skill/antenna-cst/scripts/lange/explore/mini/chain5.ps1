# цепочка: после итоговых проверок укороченного и сложенного вариантов две пробы моста под маской на рабочей сетке
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
while (-not (Test-Path C:\WORK\lange\runs\chain4.done)) { Start-Sleep -Seconds 5 }
& $py -u miniq.py explore/mq5.json "мост под маской, доводка на рабочей сетке" *> C:\WORK\lange\runs\mq5.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain5.done
