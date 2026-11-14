cd /c/WORK/reshetca7
until grep -q "FW1314 ГОТОВО" logs/fw1314_run.txt 2>/dev/null; do sleep 60; done
bash run_queue.sh queue_fw15.txt > logs/fw15_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw15 >> logs/fw15_run.txt 2>&1
echo "FW15 ГОТОВО" >> logs/fw15_run.txt
