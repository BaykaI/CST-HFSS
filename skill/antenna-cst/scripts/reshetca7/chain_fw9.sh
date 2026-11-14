cd /c/WORK/reshetca7
until grep -q "ОЧЕРЕДЬ ГОТОВА" logs/hexD_run.txt; do sleep 60; done
bash run_queue.sh queue_fw9.txt > logs/fw9_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fw9_check.py >> logs/fw9_run.txt 2>&1
