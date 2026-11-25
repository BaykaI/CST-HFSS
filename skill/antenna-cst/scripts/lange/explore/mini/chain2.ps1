# цепочка: пробы подковы, затем подбор укороченного моста под маской
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
& $py -u miniq.py explore/mq4.json "сложенный мост, пробы" *> C:\WORK\lange\runs\mq4.log
& $py -u miniopt.py mm explore/job_msm2.json fd1 11 *> C:\WORK\lange\runs\opt_mm.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain2.done
