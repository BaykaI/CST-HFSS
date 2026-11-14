#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 NIT=120
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
: > logs/xp_done.txt
cat queue_xp.txt | xargs -P 6 -I{} sh -c "\"$PY\" cross_phase.py {} 20 >> logs/xp_{}.txt 2>&1; echo \$(date +%H:%M) {} >> logs/xp_done.txt"
echo "ФАЗЫ КРЕСТОВ ГОТОВО" >> logs/xp_done.txt
