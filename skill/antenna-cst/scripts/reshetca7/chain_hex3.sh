#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"

bash run_pp.sh queue_hex3.txt > logs/hex3_progress.txt 2>&1
for pp in $(cat queue_hex3.txt | tr -d '\r'); do
  [ -f work/${pp}_out/summary.json ] || continue
  if "$PY" pol_check.py $pp >> logs/hex3_an.txt 2>&1; then
    "$PY" scan_study.py $pp >> logs/hex3_an.txt 2>&1
    for w in 16 20; do NIT=150 "$PY" wfix.py $pp 20 $w >> logs/hex3_an.txt 2>&1 & done; wait
  fi
done
echo "ТРЕУГ3 ГОТОВО" >> logs/hex3_an.txt
