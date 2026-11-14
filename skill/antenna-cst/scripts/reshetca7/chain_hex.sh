#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
for pp in pp_hex19_d7p2_K pp_hex37_d7p2_K; do
  until [ -f work/${pp}_out/summary.json ]; do sleep 60; done
  if "$PY" pol_check.py $pp >> logs/hex_an.txt 2>&1; then
    "$PY" scan_study.py $pp >> logs/hex_an.txt 2>&1
    for w in 16 20 25; do NIT=150 "$PY" wfix.py $pp 20 $w >> logs/hex_an.txt 2>&1 & done; wait
  fi
done
echo "ТРЕУГ ГОТОВО" >> logs/hex_an.txt
