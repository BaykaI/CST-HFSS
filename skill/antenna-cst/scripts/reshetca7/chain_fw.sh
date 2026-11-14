#!/bin/bash
cd /c/WORK/reshetca7
until [ $(grep -c "PP ГОТОВО" logs/pp_progress.txt) -ge 2 ]; do sleep 60; done
bash run_queue.sh queue_fw.txt > logs/fw_progress.txt 2>&1
