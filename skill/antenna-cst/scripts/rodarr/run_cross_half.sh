#!/bin/bash
# usage: run_cross_half.sh <pid> <p1> <p2> <suffix>  -- retries while the licence is busy
PY="/c/Program Files (x86)/Microsoft Visual Studio/Shared/Python39_64/python.exe"
cd /c/Users/koste/HFSS/CST_Ku_rod_array/scripts
for i in $(seq 1 40); do
  "$PY" -u array_cross.py run ${SHAPE:-cross2} $1 $2 $3 $4 > /tmp/cross_$2.log 2>&1
  if grep -q "solved ports" /tmp/cross_$2.log; then grep -E "solved|exported|Traceback" /tmp/cross_$2.log; exit 0; fi
  echo "attempt $i failed: $(grep -m1 -E 'ERROR|Error' /tmp/cross_$2.log)"; sleep 120
done
