#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 NIT=60
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
: > logs/lm_done.txt
cat queue_lm.txt | xargs -P 8 -L 1 sh -c "\"$PY\" layout_model.py \$0 \$1 >> logs/lm_\$0_\$1.txt 2>&1; echo \$(date +%H:%M) \$0 \$1 >> logs/lm_done.txt"
echo "ГОТОВО" >> logs/lm_done.txt
