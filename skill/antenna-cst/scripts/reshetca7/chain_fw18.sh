cd /c/WORK/reshetca7
bash run_queue.sh queue_fw18.txt > logs/fw18_run.txt 2>&1
for t in fw18a fw18b; do PYTHONIOENCODING=utf-8 python fwset_check.py $t >> logs/fw18_run.txt 2>&1; PYTHONIOENCODING=utf-8 python cone_check.py 35 $t >> logs/fw18_run.txt 2>&1; done
echo "FW18 ГОТОВО" >> logs/fw18_run.txt
