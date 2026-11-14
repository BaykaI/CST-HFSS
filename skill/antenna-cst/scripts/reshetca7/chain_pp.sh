#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
until grep -q "ГОТОВО3" logs/opt_prof2.txt 2>/dev/null; do sleep 30; done
python make_arrays.py > logs/make_arrays.txt 2>&1
{ grep "_d8_" queue_pp.txt; grep "_d7p2_" queue_pp.txt; grep "_d9_" queue_pp.txt; } > queue_pp_ord.txt
bash run_pp.sh queue_pp_ord.txt > logs/pp_progress.txt 2>&1
