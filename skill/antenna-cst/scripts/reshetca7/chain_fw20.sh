cd /c/WORK/reshetca7
until ! pgrep -f chain_fw19 >/dev/null; do sleep 30; done
bash run_queue.sh queue_fw20.txt > logs/fw20_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fw20_check.py >> logs/fw20_run.txt 2>&1
echo "FW20 ГОТОВО" >> logs/fw20_run.txt
