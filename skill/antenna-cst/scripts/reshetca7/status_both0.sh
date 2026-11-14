#!/bin/bash
cd /c/WORK/reshetca7
while true; do
  dn=$(grep -c "pp_" logs/both0_done.txt 2>/dev/null)
  run=$(ps -ef | grep -v grep | grep -o "wide_both.py pp_[^ ]*" | sed 's/wide_both.py pp_//' | tr '\n' ' ')
  err=$(grep -l "Traceback" logs/both0_pp_*.txt 2>/dev/null | wc -l)
  echo "$(date +%H:%M) по нормали: готово $dn/10, считаются: ${run:-—}; ошибок $err"
  grep -q "ГОТОВО0" logs/both0_done.txt 2>/dev/null && { echo "ПЕРЕСЧЁТ ПО НОРМАЛИ ГОТОВ"; exit 0; }
  sleep 300
done
