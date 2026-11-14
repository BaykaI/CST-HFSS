cd /c/WORK/reshetca7
bash run_queue.sh queue_fw19.txt > logs/fw19_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw19 >> logs/fw19_run.txt 2>&1
PYTHONIOENCODING=utf-8 python cone_check.py 35 fw19 >> logs/fw19_run.txt 2>&1
echo "FW19 ГОТОВО" >> logs/fw19_run.txt
