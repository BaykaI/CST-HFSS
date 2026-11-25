# цепочка: уход зазора у сложенного варианта, затем доводка моста под маской и укороченного на рабочей сетке
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
& $py -u miniq.py explore/mq5.json "доводка на рабочей сетке (мост под маской и укороченный с меньшими шинами)" *> C:\WORK\lange\runs\mq5.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain6a.done
& $py -u minifinal.py params_fold.json sens fd1 fd1 *> C:\WORK\lange\runs\final_fold_s.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain6.done
