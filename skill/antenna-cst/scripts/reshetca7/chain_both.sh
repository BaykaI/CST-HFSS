#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
until grep -q "АМПЛИТУДЫ ГОТОВЫ" logs/amp.txt 2>/dev/null; do sleep 30; done
cat queue_both.txt | xargs -P 3 -I{} sh -c "\"$PY\" wide_both.py {} 0,10,20,30 >> logs/both_{}.txt 2>&1; echo \$(date +%H:%M) {} >> logs/both_done.txt"
echo "ОБА ГОТОВО" >> logs/both_done.txt
