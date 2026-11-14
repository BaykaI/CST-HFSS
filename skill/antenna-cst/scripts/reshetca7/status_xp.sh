#!/bin/bash
cd /c/WORK/reshetca7
while true; do
  dn=$(grep -c "pp_" logs/xp_done.txt 2>/dev/null)
  run=$(ps -ef | grep -v grep | grep -o "cross_phase.py pp_[^ ]*" | sed 's/cross_phase.py pp_//' | sort -u | wc -l)
  err=$(grep -l "Traceback" logs/xp_pp_*.txt 2>/dev/null | wc -l)
  b=$(grep -h "ДОПУСТИМО" logs/xp_pp_*.txt 2>/dev/null | sed -E 's/^pp_([^ ]*) .*W +([0-9.]+).*/\2 \1/' | sort -rn | head -1)
  echo "$(date +%H:%M) только фазы: готово $dn/16, считается $run; ошибок $err; лучший допустимый: ${b:-—}"
  grep -q "ФАЗЫ КРЕСТОВ ГОТОВО" logs/xp_done.txt 2>/dev/null && { echo "ПОДБОР ФАЗ ГОТОВ"; exit 0; }
  sleep 300
done
