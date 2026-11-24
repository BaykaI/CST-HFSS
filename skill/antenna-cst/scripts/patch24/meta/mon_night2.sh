#!/bin/bash
# Монитор ночных расчётов (30 мин): Starlink o9/o11 и цепочка, серии метаповерхности патча (runs_*.log),
# отметки 15 мин (отчёт) и 30 мин (отчёт и самопроверка). Перезапускать после окончания.
S=/c/WORK/starlink_mini/cst; M=/c/WORK/patch24/meta
touch $S/o11.log
n9=$(wc -l < $S/o9.log); n11=$(wc -l < $S/o11.log); nc=$(wc -l < $S/chain_night.log)
declare -A NM
for f in $M/runs_*.log $M/opt_*.log; do [ -f "$f" ] && NM[$f]=$(wc -l < "$f"); done
t0=$(date +%s); k=0
while true; do
  m=$(wc -l < $S/o9.log)
  if [ $m -gt $n9 ]; then sed -n "$((n9+1)),${m}p" $S/o9.log | grep -E "лучший|ошибка|ОШИБКА|итог|Traceback" | sed -E "s/^/Starlink o9: /" | cut -c1-170; n9=$m; fi
  m=$(wc -l < $S/o11.log)
  if [ $m -gt $n11 ]; then sed -n "$((n11+1)),${m}p" $S/o11.log | grep -E "лучший|ошибка|ОШИБКА|итог|Traceback|старт" | sed -E "s/^/Starlink o11: /" | cut -c1-170; n11=$m; fi
  m=$(wc -l < $S/chain_night.log)
  if [ $m -gt $nc ]; then sed -n "$((nc+1)),${m}p" $S/chain_night.log | sed -E "s/^/цепочка: /" | cut -c1-170; nc=$m; fi
  for f in $M/runs_*.log; do
    [ -f "$f" ] || continue
    c=${NM[$f]:-0}; m=$(wc -l < "$f")
    if [ $m -gt $c ]; then sed -n "$((c+1)),${m}p" "$f" | grep -E "K<=|ОШИБКА|конец|старт|остановлено|Traceback" | sed -E "s/^/патч: /" | cut -c1-240; NM[$f]=$m; fi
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
