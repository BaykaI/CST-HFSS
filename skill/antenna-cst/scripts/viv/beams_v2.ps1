# Лучи решётки 8x8 v2 (доведённая ячейка, шаг 11,505 мм), Тейлор 30 дБ; два потока.
# Ждёт окончания расчёта S-матрицы (arr8v2q.log: "закончил").
$py = "C:\Program Files\CST Studio Suite 2026\Python\python.exe"
$prj = "C:\WORK\viv\viv_arr8v2.cst"
$T = 'taper=30,4'; $D = 'd=11.505'
$A = @(@('0','0','14.25','v2t_b00',$T), @('30','0','14.25','v2t_be30',$T), @('30','0','13.5','v2t_be30_135',$T),
       @('30','0','15','v2t_be30_15',$T), @('15','0','14.25','v2t_be15',$T))
$B = @(@('30','90','14.25','v2t_bh30',$T), @('30','90','13.5','v2t_bh30_135',$T), @('30','90','15','v2t_bh30_15',$T),
       @('15','90','14.25','v2t_bh15',$T), @('0','0','14.25','v2u_b00','taper=0,0'))
$sb = { param($py,$prj,$L,$D) foreach($j in $L){
          $a = @("-u","C:\WORK\viv\run_beam.py",$prj,"8",$j[0],$j[1],$j[2],$j[3],$D)
          if ($j[4] -ne 'taper=0,0') { $a += $j[4] }
          & $py @a 2>&1 | Select-String "луч|Traceback|Error" | Out-String } }
$jobA = Start-Job -ScriptBlock $sb -ArgumentList $py,$prj,$A,$D
$jobB = Start-Job -ScriptBlock $sb -ArgumentList $py,$prj,$B,$D
Wait-Job $jobA,$jobB | Out-Null
Receive-Job $jobA,$jobB
