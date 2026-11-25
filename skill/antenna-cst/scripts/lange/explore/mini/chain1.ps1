# цепочка: дождаться очереди mq2, затем проба подковы под маской, затем подбор укороченного моста под маской
$env:PYTHONIOENCODING = "utf-8"
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
Set-Location C:\WORK\lange
$p0 = [int](Get-Content C:\WORK\lange\runs\mq2.pid)
try { Wait-Process -Id $p0 -ErrorAction Stop } catch {}
& $py -u miniq.py explore/mq3.json "сложенный мост под маской, проба" *> C:\WORK\lange\runs\mq3.log
& $py -u miniopt.py msm explore/job_msm.json fd1 11 *> C:\WORK\lange\runs\opt_msm.log
"done" | Out-File -Encoding ascii C:\WORK\lange\runs\chain1.done
