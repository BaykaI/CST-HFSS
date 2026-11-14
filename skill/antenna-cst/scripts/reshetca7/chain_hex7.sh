cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
bash run_pp.sh queue_hex7.txt > logs/hex7_pp.txt 2>&1
pp=pp_hex37_d7_U
python pol_check.py $pp > logs/hex7_an.txt 2>&1
python scan_study.py $pp >> logs/hex7_an.txt 2>&1
python sub_perangle4.py $pp c7 24 20,25 >> logs/hex7_an.txt 2>&1
echo "HEX7 ГОТОВО" >> logs/hex7_an.txt
