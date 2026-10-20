#!/bin/bash
# последовательный прогон спецификаций: batch.sh spec1 spec2 ...
cd /c/Users/koste/HFSS/reshetca2_review
for s in "$@"; do
  PYTHONIOENCODING=utf-8 "/c/Program Files (x86)/Microsoft Visual Studio/Shared/Python39_64/python.exe" gen.py specs/$s.json 2>&1 | grep -v interactive | tail -2 | sed "s/^/[$s] /"
done
