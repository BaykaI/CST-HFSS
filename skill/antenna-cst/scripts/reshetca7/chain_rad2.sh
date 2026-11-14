#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
until grep -q "ЛУЧШЕЕ" logs/opt_step2.txt 2>/dev/null; do sleep 30; done
python opt_rad.py prof2 45 > logs/opt_prof2.txt 2>&1
echo "ГОТОВО2" >> logs/opt_prof2.txt
