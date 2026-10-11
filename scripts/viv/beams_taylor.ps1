# Лучи решётки 8x8 с распределением Тейлора (30 дБ и 25 дБ, n=4), два потока
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
$prj = "C:\WORK\viv\viv_arr8.cst"
$A = @(@('0','0','14.25','t30_b00','taper=30,4'), @('30','0','14.25','t30_be30','taper=30,4'),
       @('30','90','14.25','t30_bh30','taper=30,4'), @('15','0','14.25','t30_be15','taper=30,4'))
$B = @(@('0','0','14.25','t25_b00','taper=25,4'), @('30','0','14.25','t25_be30','taper=25,4'),
       @('30','90','14.25','t25_bh30','taper=25,4'), @('15','90','14.25','t30_bh15','taper=30,4'))
$sb = { param($py,$prj,$L) foreach($j in $L){ & $py -u C:\WORK\viv\run_beam.py $prj 8 $j[0] $j[1] $j[2] $j[3] $j[4] 2>&1 | Select-String "луч|Traceback|Error" | Out-String } }
$jobA = Start-Job -ScriptBlock $sb -ArgumentList $py,$prj,$A
$jobB = Start-Job -ScriptBlock $sb -ArgumentList $py,$prj,$B
Wait-Job $jobA,$jobB | Out-Null
Receive-Job $jobA,$jobB
