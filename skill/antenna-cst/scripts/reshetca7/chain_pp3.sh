#!/bin/bash
cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
while ps -ef | grep -v grep | grep -q "gen_ports.py"; do sleep 20; done
bash run_pp.sh queue_pp_ord.txt >> logs/pp_progress.txt 2>&1
bash run_pp.sh queue_pp_P.txt >> logs/pp_progress.txt 2>&1
