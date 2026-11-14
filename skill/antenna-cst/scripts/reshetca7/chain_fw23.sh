cd /c/WORK/reshetca7
bash run_queue.sh queue_fw23.txt > logs/fw23_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fw23_check.py >> logs/fw23_run.txt 2>&1
echo "FW23 ГОТОВО" >> logs/fw23_run.txt
