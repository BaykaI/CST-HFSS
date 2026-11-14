#!/bin/bash
# анализ одной решётки: ждёт покомпонентный расчёт, затем фазы (широкий луч по нормали), сканирование, широкий луч с сектором
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
pp=$1
until [ -f work/${pp}_out/summary.json ]; do sleep 60; done
L=logs/an_$pp.txt
"$PY" wide_phase_new.py $pp anal >> $L 2>&1
case $pp in *_d9_*) FREE="";; *) FREE=free;; esac
[ -n "$FREE" ] && "$PY" wide_phase_new.py $pp freem 80 2 >> $L 2>&1
"$PY" scan_study.py $pp >> $L 2>&1
"$PY" wide_scan_opt.py $pp 0,10,20,30 $FREE >> $L 2>&1
echo "АНАЛИЗ ГОТОВ $pp" >> $L
echo "$(date +%H:%M) $pp" >> logs/an_done.txt
