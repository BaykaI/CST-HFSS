cd /c/WORK/reshetca7
bash run_queue.sh queue_fw24.txt > logs/fw24_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw24 >> logs/fw24_run.txt 2>&1
PYTHONIOENCODING=utf-8 python cone_check.py 35 fw24 >> logs/fw24_run.txt 2>&1
echo "FW24 ГОТОВО" >> logs/fw24_run.txt
