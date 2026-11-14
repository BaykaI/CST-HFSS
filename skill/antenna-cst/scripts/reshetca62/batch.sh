#!/bin/bash
# последовательный прогон спецификаций: batch.sh spec1 spec2 ...
cd /c/WORK/reshetca62
for s in "$@"; do
  PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" gen.py specs/$s.json 2>&1 | grep -v interactive | tail -2 | sed "s/^/[$s] /"
done
