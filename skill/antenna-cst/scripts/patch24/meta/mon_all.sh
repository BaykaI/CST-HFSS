#!/bin/bash
# Общий монитор (30 мин): мост Ланге (этапы и каждый восьмой расчёт), очередь МП (ошибки, результаты разведки),
# подборы МП (лучшие точки), отметки 15/30 мин.
M=/c/WORK/patch24/meta
L=/c/WORK/lange/progress.log
declare -A N
for f in $L $M/runs_q5.log $M/runs_optq5.log $M/opt_*.log; do [ -f "$f" ] && N[$f]=$(wc -l < "$f"); done
t0=$(date +%s); k=0; c=0
while true; do
  if [ -f $L ]; then
    m=$(wc -l < $L); n=${N[$L]:-0}
    if [ $m -gt $n ]; then
      while IFS= read -r ln; do
        if echo "$ln" | grep -q "расчёт [0-9]"; then c=$((c+1)); [ $((c%8)) -eq 0 ] && echo "мост: $ln" | cut -c1-230
        else echo "мост: $ln" | cut -c1-230; fi
      done < <(sed -n "$((n+1)),${m}p" $L)
      N[$L]=$m
    fi
  fi
  for f in $M/runs_q5.log $M/runs_optq5.log; do
    [ -f "$f" ] || continue
    n=${N[$f]:-0}; m=$(wc -l < "$f")
    if [ $m -gt $n ]; then sed -n "$((n+1)),${m}p" "$f" | grep -E "ОШИБКА|Traceback|конец|остановлено|  (D3|B3|G3|H3|F[0-9A-Za-z]*|X_|FIN|TOL)[^ ]* \|" | sed -E "s/^/МП: /" | cut -c1-200; N[$f]=$m; fi
  done
  for f in $M/opt_*.log; do
    [ -f "$f" ] || continue
    n=${N[$f]:-0}; m=$(wc -l < "$f")
    if [ $m -gt $n ]; then sed -n "$((n+1)),${m}p" "$f" | grep -E "лучший|ОШИБКА|итог" | sed -E "s/^/подбор $(basename $f .log | sed s/opt_//): /" | cut -c1-200; N[$f]=$m; fi
  done
  el=$(( $(date +%s) - t0 ))
  if [ $el -ge $(( (k+1)*900 )) ]; then
    k=$((k+1))
    if [ $((k%2)) -eq 0 ]; then echo "$(date +%H:%M) отметка 30 мин: отчёт и самопроверка"; else echo "$(date +%H:%M) отметка 15 мин: отчёт"; fi
  fi
  [ $el -ge 1790 ] && break
  sleep 20
done
