cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
bash run_pp.sh queue_hex705.txt > logs/hex705_pp.txt 2>&1
pp=pp_hex37_d7p05_U
python pol_check.py $pp > logs/hex705_an.txt 2>&1
python scan_study.py $pp >> logs/hex705_an.txt 2>&1
python sub_perangle4.py $pp c7 24 20 >> logs/hex705_an.txt 2>&1
echo "705 ГОТОВО" >> logs/hex705_an.txt
