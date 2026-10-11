# Пакет лучей решётки 8x8: два параллельных потока, каждый последовательно
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
$prj = "C:\WORK\viv\viv_arr8.cst"
$A = @(@('0','0','14.25','b00_1425'), @('30','0','13.5','be30_135'), @('30','0','15','be30_15'),
       @('15','0','14.25','be15_1425'), @('30','45','14.25','bd30_1425'))
$B = @(@('30','90','14.25','bh30_1425'), @('30','90','13.5','bh30_135'), @('30','90','15','bh30_15'),
       @('15','90','14.25','bh15_1425'))
$jobA = Start-Job -ScriptBlock { param($py,$prj,$L) foreach($j in $L){ & $py -u C:\WORK\viv\run_beam.py $prj 8 $j[0] $j[1] $j[2] $j[3] 2>&1 | Select-String "луч|Traceback|Error" } } -ArgumentList $py,$prj,$A
$jobB = Start-Job -ScriptBlock { param($py,$prj,$L) foreach($j in $L){ & $py -u C:\WORK\viv\run_beam.py $prj 8 $j[0] $j[1] $j[2] $j[3] 2>&1 | Select-String "луч|Traceback|Error" } } -ArgumentList $py,$prj,$B
Wait-Job $jobA,$jobB | Out-Null
Receive-Job $jobA,$jobB
