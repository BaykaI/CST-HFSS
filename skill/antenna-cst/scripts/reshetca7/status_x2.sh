#!/bin/bash
cd /c/WORK/reshetca7
while true; do
  if ! grep -q "КРЕСТЫ ГОТОВО" logs/x_done.txt 2>/dev/null; then
    dn=$(grep -c "pp_" logs/x_done.txt); run=$(ps -ef | grep -v grep | grep -o "cross_opt.py pp_[^ ]*" | sed 's/cross_opt.py pp_//' | sort -u | tr '\n' ' ')
    echo "$(date +%H:%M) первый проход: $dn/28, считаются: ${run:-—}"
  else
    dn=$(grep -c "pp_" logs/x2_done.txt 2>/dev/null); run=$(ps -ef | grep -v grep | grep -o "cross_refine.py pp_[^ ]*" | sed 's/cross_refine.py pp_//' | sort -u | tr '\n' ' ')
    b=$(grep -h "второй проход: W" logs/x2_pp_*.txt 2>/dev/null | grep ДОПУСТИМО | sed -E 's/^pp_([^ ]*) .*W +([0-9.]+).*/\2 \1/' | sort -rn | head -1)
    err=$(grep -l "Traceback" logs/x2_pp_*.txt 2>/dev/null | wc -l)
    x3=$(for f in logs/x3_pp_*.txt; do n=$(basename $f .txt | sed 's/x3_pp_//'); w=$(grep -h "ДОПУСТИМО" $f | sed -E 's/.*W +([0-9.]+).*//' | sort -rn | head -1); echo -n "$n ${w:-…}; "; done)
    echo "$(date +%H:%M) второй проход: $dn/12, считаются: ${run:-—}; ошибок $err; лучший: ${b:-—} | углублённый: $x3"
    grep -q "ВТОРОЙ ПРОХОД ГОТОВ" logs/x2_done.txt 2>/dev/null && { echo "ВТОРОЙ ПРОХОД ГОТОВ"; exit 0; }
  fi
  sleep 300
done
