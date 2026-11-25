# цепочка: итоговые проверки моста под маской (рабочая и мелкая сетка, допуски на рабочей сетке), допуски укороченного моста
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
while (-not (Test-Path C:\WORK\lange\runs\chain6.done)) { Start-Sleep -Seconds 5 }
& $py -u minifinal.py params_mask.json conv fd fd *> C:\WORK\lange\runs\final_mask.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain7a.done
& $py -u minifinal.py params_mask.json sens fd fd only nominal,gap_plus20,gap_minus20 *> C:\WORK\lange\runs\final_mask_s1.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain7b.done
& $py -u minifinal.py params_mask.json conv fd fd,fdx *> C:\WORK\lange\runs\final_mask2.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain7c.done
& $py -u minifinal.py params_short.json sens fd1 fd1 *> C:\WORK\lange\runs\final_short_s.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain7d.done
& $py -u minifinal.py params_mask.json sens fd fd only mask_eps_plus,mask_eps_minus,eps_plus02,eps_minus02 *> C:\WORK\lange\runs\final_mask_s2.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain7.done
