#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=3
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
cat queue_amp.txt | xargs -P 3 -n 6 "$PY" amp_study.py > logs/amp.txt 2>&1
echo "АМПЛИТУДЫ ГОТОВЫ" >> logs/amp.txt
