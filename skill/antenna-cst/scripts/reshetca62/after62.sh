#!/bin/bash
# после основной очереди: поэлементные расчёты (5 решёток) и упаковка в data\*.npz
cd /c/WORK/reshetca62
until grep -q "ОЧЕРЕДЬ ГОТОВА" logs/queue62_progress.txt; do sleep 60; done
bash run_pp.sh queue_pp62.txt > logs/pp62_progress.txt 2>&1
PYTHONIOENCODING=utf-8 python pack_npz.py $(cat queue_pp62.txt) >> logs/pp62_progress.txt 2>&1
echo "ВСЁ ГОТОВО" >> logs/pp62_progress.txt
