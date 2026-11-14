cd /c/WORK/reshetca7
bash run_queue.sh queue_fw21.txt > logs/fw21_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw21 >> logs/fw21_run.txt 2>&1
PYTHONIOENCODING=utf-8 python cone_check.py 35 fw21 >> logs/fw21_run.txt 2>&1
echo "FW21 ГОТОВО" >> logs/fw21_run.txt
