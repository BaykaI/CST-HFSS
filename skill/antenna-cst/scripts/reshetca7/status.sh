#!/bin/bash
# строка состояния очереди дополнительных решёток раз в 5 минут; выход, когда очередь и анализ закончены
cd /c/WORK/reshetca7
while true; do
  tot=$(grep -c . queue_pp_extra.txt)
  done_=$(grep -c "rc=" logs/pp_extra_progress.txt 2>/dev/null)
  err=$(grep "rc=" logs/pp_extra_progress.txt | grep -vc "rc=0")
  cur=$(ps -ef | grep -v grep | grep -o "specs/pp_[^ ]*\.json" | head -1 | sed 's/specs\///; s/\.json//')
  avg=$(grep -o "rc=0 [0-9]*" logs/pp_extra_progress.txt | tail -n 6 | awk '{s+=$2; n++} END {if (n) printf "%d", s/n/60; else print 0}')
  left=$((tot - done_))
  eta=$(date -d "+$((left * avg)) min" +%H:%M 2>/dev/null)
  an=$(grep -c "_G\|p20" logs/an_done.txt 2>/dev/null)
  echo "$(date +%H:%M) решётки $done_/$tot, сейчас ${cur:-—}, ~${avg} мин/шт, окончание ~$eta, ошибок $err; анализ готов: $an"
  if [ "$left" -le 0 ] && grep -q "ВСЁ ДОП" logs/an_done.txt 2>/dev/null; then echo "ВСЁ ГОТОВО"; exit 0; fi
  sleep 300
done
