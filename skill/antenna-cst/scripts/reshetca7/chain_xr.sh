#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 NIT=120
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
: > logs/xr_done.txt
run() { SUF=$1 SLT_OPT=$2 SLT_FIN=$3 "$PY" cross_phase.py $4 $5 > logs/xr_$1_$4_$5.txt 2>&1; echo "$(date +%H:%M) $1 $4 $5" >> logs/xr_done.txt; }
run m106 -10.6 -10.6 pp_p20_d7p2_U 20 &
run s9 -9.0 -9.0 pp_p20_d7p2_U 20 &
run s8 -8.0 -8.0 pp_p20_d7p2_U 20 &
run s9 -9.0 -9.0 pp_p20_d7p2_K 20 &
run s8 -8.0 -8.0 pp_p20_d7p2_K 20 &
run m106 -10.6 -10.6 pp_p20_d7p2_U 10 &
wait
echo "ГОТОВО" >> logs/xr_done.txt
