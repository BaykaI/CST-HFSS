# цепочка: подбор укороченного моста под маской (зазор переменная), с фильтром одиночных выбросов
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
& $py -u miniopt.py mn explore/job_mn.json fd1 11 *> C:\WORK\lange\runs\opt_mn.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain2.done
