#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
python opt_rad.py short 35 > logs/opt_short.txt 2>&1
python opt_rad.py prof2 45 > logs/opt_prof2.txt 2>&1
echo "ГОТОВО3" >> logs/opt_prof2.txt
