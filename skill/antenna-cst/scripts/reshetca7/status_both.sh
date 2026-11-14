#!/bin/bash
# строка состояния подбора амплитуд и фаз раз в 5 минут; выход по окончании
cd /c/WORK/reshetca7
while true; do
  tot=$(grep -c . queue_both.txt)
  dn=$(grep -c "pp_" logs/both_done.txt 2>/dev/null)
  run=$(ps -ef | grep -v grep | grep -o "wide_both.py pp_[^ ]*" | sed 's/wide_both.py //' | tr '\n' ' ')
  last=$(grep -h "Θ=" logs/both_pp_*.txt 2>/dev/null | wc -l)
  err=$(grep -l "Traceback" logs/both_pp_*.txt 2>/dev/null | wc -l)
  left=$((tot - dn))
  echo "$(date +%H:%M) решёток готово $dn/$tot, считаются: ${run:-—}; секторов готово $last/40; ошибок $err; окончание ~$(date -d "+$(( (left + 2) / 3 * 70 )) min" +%H:%M)"
  grep -q "ОБА ГОТОВО" logs/both_done.txt 2>/dev/null && { echo "ПОДБОР ГОТОВ"; exit 0; }
  sleep 300
done
