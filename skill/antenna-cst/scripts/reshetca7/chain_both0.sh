#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
: > logs/both0_done.txt
cat queue_both.txt | xargs -P 3 -I{} sh -c "\"$PY\" wide_both.py {} 0 >> logs/both0_{}.txt 2>&1; echo \$(date +%H:%M) {} >> logs/both0_done.txt"
echo "ГОТОВО0" >> logs/both0_done.txt
