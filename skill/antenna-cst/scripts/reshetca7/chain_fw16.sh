cd /c/WORK/reshetca7
bash run_queue.sh queue_fw16.txt > logs/fw16_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw16 >> logs/fw16_run.txt 2>&1
PYTHONIOENCODING=utf-8 python cone_check.py 35 fw16 >> logs/fw16_run.txt 2>&1
echo "FW16 ГОТОВО" >> logs/fw16_run.txt
