#!/bin/bash
cd /c/WORK/reshetca7
get() { cat logs/hex2_an.txt logs/hex3_an.txt logs/wfixl_*.txt 2>/dev/null | grep -h 'поляризации\|узкий луч\|строгий УБЛ' | sed 's/ (.*//; s/; худший УБЛ.*наименьшая ширина/, ширина/'; }
seen=$(get); t=0
while true; do
  sleep 60; t=$((t+1)); new=$(get)
  diff <(echo "$seen") <(echo "$new") | grep '^>' | sed 's/^> //'; seen="$new"
  grep -q ГОТОВО logs/wfixl_done.txt && grep -q "ТРЕУГ2 ГОТОВО" logs/hex2_an.txt 2>/dev/null && { echo "ВСЁ ГОТОВО"; exit 0; }
  [ $((t % 29)) -eq 0 ] && echo "$(date +%H:%M) подбор широкого: $(grep -c pp_ logs/wfixl_done.txt)/12; CST вариантов 19: $(grep -c rc= logs/hex2_progress.txt 2>/dev/null)/3"
done
