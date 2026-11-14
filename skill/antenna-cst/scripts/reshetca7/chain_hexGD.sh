#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
until ! tasklist | grep -qi "CST DESIGN"; do sleep 60; done
sleep 30
bash run_pp.sh queue_hexGD.txt > logs/hexGD_pp.txt 2>&1
pp=pp_hex37_d7p2_GD
[ -f work/${pp}_out/summary.json ] || { echo "НЕТ РАСЧЁТА" >> logs/hexGD_an.txt; exit; }
"$PY" pol_check.py $pp >> logs/hexGD_an.txt 2>&1
"$PY" scan_study.py $pp >> logs/hexGD_an.txt 2>&1
"$PY" sub7_2deg.py $pp >> logs/hexGD_an.txt 2>&1 &
"$PY" sub_perangle3.py $pp c7 20 20,15,10,5 >> logs/hexGD_perang.txt 2>&1 &
for s in c7 c13 c19; do "$PY" sub_onoff.py $pp $s 20 > logs/hexGD_onoff_$s.txt 2>&1 & done
wait
echo "ГИБРИД ГОТОВО" >> logs/hexGD_an.txt
