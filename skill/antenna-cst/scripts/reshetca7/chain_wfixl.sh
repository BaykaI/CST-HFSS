#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 NIT=120
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
: > logs/wfixl_done.txt
cat queue_wfixl.txt | xargs -P 6 -L 1 sh -c "\"$PY\" wfix.py \$0 20 \$1 >> logs/wfixl_\$0_\$1.txt 2>&1; echo \$(date +%H:%M) \$0 \$1 >> logs/wfixl_done.txt"
echo "ГОТОВО" >> logs/wfixl_done.txt
