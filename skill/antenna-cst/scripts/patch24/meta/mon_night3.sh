#!/bin/bash
# Монитор (30 мин), тихий: ошибки и старт/конец очередей, новые лучшие точки подборов, отметки 15/30 мин.
M=/c/WORK/patch24/meta
declare -A NM
for f in $M/runs_*.log $M/opt_*.log; do [ -f "$f" ] && NM[$f]=$(wc -l < "$f"); done
t0=$(date +%s); k=0
while true; do
  for f in $M/runs_*.log; do
    [ -f "$f" ] || continue
    c=${NM[$f]:-0}; m=$(wc -l < "$f")
    if [ $m -gt $c ]; then sed -n "$((c+1)),${m}p" "$f" | grep -E "ОШИБКА|конец|старт|остановлено|Traceback" | sed -E "s/^/очередь: /" | cut -c1-200; NM[$f]=$m; fi
  done
  for f in $M/opt_*.log; do
    [ -f "$f" ] || continue
    c=${NM[$f]:-0}; m=$(wc -l < "$f")
    if [ $m -gt $c ]; then sed -n "$((c+1)),${m}p" "$f" | grep -E "лучший|ОШИБКА|итог|старт" | sed -E "s/^/подбор $(basename $f .log | sed s/opt_//): /" | cut -c1-200; NM[$f]=$m; fi
  done
  el=$(( $(date +%s) - t0 ))
  if [ $el -ge $(( (k+1)*900 )) ]; then
    k=$((k+1))
    if [ $((k%2)) -eq 0 ]; then echo "$(date +%H:%M) отметка 30 мин: отчёт и самопроверка"; else echo "$(date +%H:%M) отметка 15 мин: отчёт"; fi
  fi
  [ $el -ge 1800 ] && break
  sleep 20
done
