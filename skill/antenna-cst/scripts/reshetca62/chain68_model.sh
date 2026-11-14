#!/bin/bash
cd /c/WORK/reshetca62
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=4
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
"$PY" scan_sweep.py B3 B4 "B′3" > logs/m68_scan.txt 2>&1
"$PY" extra62.py > logs/m68_extra.txt 2>&1
"$PY" mc_tol.py > logs/m68_mc.txt 2>&1
echo "МОДЕЛЬ 6,8 ГОТОВА" >> logs/m68_scan.txt
