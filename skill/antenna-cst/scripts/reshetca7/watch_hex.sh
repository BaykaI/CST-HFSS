#!/bin/bash
# новые строки результатов (поляризация, узкий луч, широкий) — сразу; сводка CST — раз в 30 мин; выход — когда обе цепочки готовы
cd /c/WORK/reshetca7
seen=$(cat logs/hex_an.txt logs/hex2_an.txt 2>/dev/null | grep -h 'поляризации\|узкий луч\|строгий УБЛ' | sed 's/ (.*//')
t=0
while true; do
  sleep 60; t=$((t+1))
  new=$(cat logs/hex_an.txt logs/hex2_an.txt 2>/dev/null | grep -h 'поляризации\|узкий луч\|строгий УБЛ' | sed 's/ (.*//')
  diff <(echo "$seen") <(echo "$new") | grep '^>' | sed 's/^> //'
  seen="$new"
  grep -q "ТРЕУГ ГОТОВО" logs/hex_an.txt && grep -q "ТРЕУГ2 ГОТОВО" logs/hex2_an.txt 2>/dev/null && { echo "ВСЕ ТРЕУГОЛЬНЫЕ ГОТОВЫ"; exit 0; }
  [ $((t % 29)) -eq 0 ] && echo "$(date +%H:%M) CST вариантов 19: $(grep -c rc= logs/hex2_progress.txt 2>/dev/null)/3"
done
