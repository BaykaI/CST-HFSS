# цепочка: после подбора под маской итоговые проверки укороченного и сложенного вариантов (рабочая сетка, уход зазора)
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
while (-not (Test-Path C:\WORK\lange\runs\chain2.done)) { Start-Sleep -Seconds 5 }
& $py -u minifinal.py params_short.json conv fd1 fd1,fd *> C:\WORK\lange\runs\final_short.log
& $py -u minifinal.py params_fold.json conv fd1 fd1,fd *> C:\WORK\lange\runs\final_fold.log
& $py -u minifinal.py params_short.json sens fd1 fd1 only nominal,gap_plus20,gap_minus20 *> C:\WORK\lange\runs\final_short_s.log
& $py -u minifinal.py params_fold.json sens fd1 fd1 only nominal,gap_plus20,gap_minus20 *> C:\WORK\lange\runs\final_fold_s.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain3.done
