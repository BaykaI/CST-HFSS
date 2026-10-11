#!/bin/bash
cd /c/Users/koste/HFSS/CST_Ku_rod_array/scripts
until [ "$(ls ../results/ffe/tcross4_port*.json 2>/dev/null | wc -l)" -ge 48 ]; do sleep 30; done
echo "all 48 ports exported $(date +%H:%M)"
for iso in none in; do
  echo "=== analysis ISO=$iso"
  PS=dual TAPER=cos WIDE=1 ISO=$iso PYTHONIOENCODING=utf-8 python3.12 analyze_cross.py tcross4 2>&1 | grep -E "scan|taper|Traceback|Error"
  echo "=== wrap_opt ISO=$iso"
  ISO=$iso PYTHONIOENCODING=utf-8 python3.12 wrap_opt.py tcross4 cos 2>&1 | grep -E "SLL|Traceback|Error"
done
echo "pipeline done $(date +%H:%M)"
