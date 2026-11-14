#!/bin/bash
# последовательный прогон очереди (один решатель за раз): run_queue.sh [файл очереди]; уже посчитанное здесь пропускается
cd /c/WORK/reshetca62
Q=${1:-queue_run.txt}
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
mkdir -p logs
n=$(grep -c . "$Q"); k=0
while read -r s; do
  s=${s%$''}
  [ -z "$s" ] && continue
  k=$((k+1))
  if [ -f "work/${s}_out/summary.json" ] && ! grep -q '"from_npz"' "work/${s}_out/summary.json"; then
    echo "$(date +%H:%M:%S) [$k/$n] $s — уже есть"; continue
  fi
  find work -maxdepth 2 -name "*.lok" -newer "$Q" -delete 2>/dev/null
  t0=$(date +%s)
  PYTHONIOENCODING=utf-8 "$PY" gen.py "specs/$s.json" > "logs/$s.txt" 2>&1
  rc=$?
  st=$(grep -a -E "^solver|ОШИБКА|Error|Traceback" "logs/$s.txt" | tail -1)
  echo "$(date +%H:%M:%S) [$k/$n] $s rc=$rc $(( $(date +%s) - t0 )) с | $st"
done < "$Q"
echo "$(date +%H:%M:%S) ОЧЕРЕДЬ ГОТОВА"
