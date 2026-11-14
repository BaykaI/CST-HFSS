#!/bin/bash
# покомпонентные расчёты по очереди (один решатель за раз)
cd /c/WORK/reshetca62
for s in $(cat ${1:-queue_pp.txt} | tr -d '\r'); do
  [ -f work/${s}_out/summary.json ] && { echo "$(date +%H:%M) $s уже есть"; continue; }
  t0=$(date +%s)
  PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" gen_ports.py specs/$s.json > logs/$s.txt 2>&1
  echo "$(date +%H:%M) $s rc=$? $(( $(date +%s) - t0 )) с | $(grep -a -E '^solver|ОШИБКА|Traceback' logs/$s.txt | tail -1)"
done
echo "PP ГОТОВО"
