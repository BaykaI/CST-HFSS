#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
for f in cone step prof dome; do python opt_rad.py $f 45 > logs/opt_$f.txt 2>&1; done
echo "ИЗЛУЧАТЕЛИ ГОТОВЫ" >> logs/opt_dome.txt
