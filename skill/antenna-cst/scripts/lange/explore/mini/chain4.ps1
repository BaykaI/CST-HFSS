# цепочка итоговых проверок: мост под маской (грубая и рабочая сетка), укороченный и сложенный (сетка, уход зазора)
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
& $py -u minifinal.py params_mask.json conv fd1 fd1,fd *> C:\WORK\lange\runs\final_mask.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain4a.done
& $py -u minifinal.py params_short.json conv fd1 fd1,fd *> C:\WORK\lange\runs\final_short.log
& $py -u minifinal.py params_fold.json conv fd1 fd1,fd *> C:\WORK\lange\runs\final_fold.log
& $py -u minifinal.py params_short.json sens fd1 fd1 only nominal,gap_plus20,gap_minus20 *> C:\WORK\lange\runs\final_short_s.log
& $py -u minifinal.py params_fold.json sens fd1 fd1 only nominal,gap_plus20,gap_minus20 *> C:\WORK\lange\runs\final_fold_s.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain4.done
