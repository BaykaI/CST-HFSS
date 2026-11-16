#!/bin/bash
# ждёт, пока подгонка цепи nI встанет (12 вариантов без улучшения) или закончится, затем запускает общую подгонку nJ
cd /c/WORK/bilet15
while true; do
  if grep -q "итог" nI.out; then break; fi
  last=$(grep -n "лучший" nI.out | tail -1 | cut -d: -f1)
  tot=$(wc -l < nI.out)
  nafter=$(tail -n +$last nI.out | grep -c "x=")
  if [ "$nafter" -ge 12 ]; then break; fi
  sleep 30
done
for f in _my_cst_pid_*.txt; do p=${f#_my_cst_pid_}; p=${p%.txt}; taskkill //PID $p //F >/dev/null 2>&1; taskkill //PID $(cat $f) //T //F >/dev/null 2>&1; rm -f $f; done
sleep 3
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" opt_net.py nJ nI_best.json vars=w1,l1,w2,l2,ins,Ly1,Ly2,Wx2,h2 mesh=fd fa=1.365 fb=1.635 wmin=3 maxfev=150 sc=0.4 > nJ.out 2>&1
