#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
while ps -ef | grep -v grep | grep -q "gen_ports.py"; do sleep 20; done
python opt_rad.py prof3 45 > logs/opt_prof3.txt 2>&1
python make_arrays.py 8,7.2,9 prof3 > logs/make_arrays_p.txt 2>&1
cp queue_pp.txt queue_pp_P.txt
bash run_pp.sh queue_pp_ord.txt > logs/pp_progress.txt 2>&1
bash run_pp.sh queue_pp_P.txt >> logs/pp_progress.txt 2>&1
