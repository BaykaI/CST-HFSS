#!/bin/bash
cd /c/WORK/reshetca7
while true; do
  dn=$(grep -c "pp_" logs/x_done.txt 2>/dev/null); tot=$(grep -c . queue_x.txt)
  run=$(ps -ef | grep -v grep | grep -o "cross_opt.py pp_[^ ]*" | sed 's/cross_opt.py pp_//' | sort -u | tr '\n' ' ')
  err=$(grep -l "Traceback" logs/x_pp_*.txt 2>/dev/null | wc -l)
  best=$(grep -h "ДОПУСТИМО" logs/x_pp_*.txt 2>/dev/null | sed 's/.*Θ=\[20.0\] //; s/ (.*//' | awk '{print $NF" "$0}' | sort -k1 -n | tail -0)
  b=$(grep -h "ДОПУСТИМО" logs/x_pp_*.txt 2>/dev/null | sed -E 's/^pp_([^ ]*) .*W +([0-9.]+).*/\2 \1/' | sort -rn | head -1)
  echo "$(date +%H:%M) кресты $dn/$tot, считаются: ${run:-—}; ошибок $err; лучший пока: ${b:-—}"
  grep -q "КРЕСТЫ ГОТОВО" logs/x_done.txt 2>/dev/null && { echo "ПОДБОР КРЕСТОВ ГОТОВ"; exit 0; }
  sleep 300
done
