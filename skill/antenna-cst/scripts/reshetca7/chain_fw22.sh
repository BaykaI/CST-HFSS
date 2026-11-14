cd /c/WORK/reshetca7
bash run_queue.sh queue_fw22.txt > logs/fw22_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fw22_check.py >> logs/fw22_run.txt 2>&1
echo "FW22 ГОТОВО" >> logs/fw22_run.txt
