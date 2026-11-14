#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 NIT=150
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
: > logs/x_done.txt
cat queue_x.txt | xargs -P 4 -I{} sh -c "\"$PY\" cross_opt.py {} 20 >> logs/x_{}.txt 2>&1; echo \$(date +%H:%M) {} >> logs/x_done.txt"
echo "КРЕСТЫ ГОТОВО" >> logs/x_done.txt
