cd /c/WORK/reshetca7
until grep -q "U ГОТОВО" logs/hexU_an.txt 2>/dev/null; do sleep 60; done
bash run_queue.sh queue_fw1314.txt > logs/fw1314_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw13 >> logs/fw1314_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw14 >> logs/fw1314_run.txt 2>&1
echo "FW1314 ГОТОВО" >> logs/fw1314_run.txt
