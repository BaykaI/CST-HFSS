cd /c/WORK/reshetca7
until grep -q "PP ГОТОВО" logs/hexGD_pp.txt 2>/dev/null; do sleep 60; done
sleep 30; until ! tasklist | grep -qi "CST DESIGN"; do sleep 30; done
bash run_queue.sh queue_fw10.txt > logs/fw10_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw10 >> logs/fw10_run.txt 2>&1
bash run_queue.sh queue_fw11.txt > logs/fw11_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw11 >> logs/fw11_run.txt 2>&1
bash run_queue.sh queue_fw12.txt > logs/fw12_run.txt 2>&1
PYTHONIOENCODING=utf-8 python fwset_check.py fw12 >> logs/fw12_run.txt 2>&1
bash run_pp.sh queue_hexU.txt > logs/hexU_pp.txt 2>&1
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
pp=pp_hex37_d7p2_U
python pol_check.py $pp >> logs/hexU_an.txt 2>&1
python scan_study.py $pp >> logs/hexU_an.txt 2>&1
for s in c7 c7+13+23 c7+6+26 c7+6+26+13 c7+13; do python sub_perangle3.py $pp $s 24 20,15,10 > logs/U24_$s.txt 2>&1 & done; wait
echo "U ГОТОВО" >> logs/hexU_an.txt
