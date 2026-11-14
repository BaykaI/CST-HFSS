cd /c/WORK/reshetca7
until grep -q "PP ГОТОВО" logs/hexU2_pp.txt 2>/dev/null; do sleep 60; done
bash run_queue.sh queue_fw17.txt > logs/fw17_run.txt 2>&1
for t in fw17_15 fw17_10; do PYTHONIOENCODING=utf-8 python fwset_check.py $t >> logs/fw17_run.txt 2>&1; PYTHONIOENCODING=utf-8 python cone_check.py 35 $t >> logs/fw17_run.txt 2>&1; done
echo "FW17 ГОТОВО" >> logs/fw17_run.txt
