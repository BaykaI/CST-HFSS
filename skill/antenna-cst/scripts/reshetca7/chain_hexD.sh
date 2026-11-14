#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
until grep -q "fw9_hex37G_t7D20" logs/fw9_run.txt 2>/dev/null && ! tasklist | grep -qi "CST DESIGN"; do sleep 60; done
sleep 30
bash run_pp.sh queue_hexD.txt > logs/hexD_pp.txt 2>&1
pp=pp_hex37_d7p2_D
[ -f work/${pp}_out/summary.json ] || { echo "НЕТ РАСЧЁТА" >> logs/hexD_an.txt; exit; }
"$PY" pol_check.py $pp >> logs/hexD_an.txt 2>&1
"$PY" scan_study.py $pp >> logs/hexD_an.txt 2>&1
"$PY" sub7_2deg.py $pp >> logs/hexD_an.txt 2>&1 &
"$PY" sub_perangle3.py $pp c7 20 20,15,10,5 >> logs/hexD_perang.txt 2>&1 &
for s in c7 c13 c19; do "$PY" sub_onoff.py $pp $s 20 > logs/hexD_onoff_$s.txt 2>&1 & done
wait
echo "ГОЛОВКА ГОТОВО" >> logs/hexD_an.txt
