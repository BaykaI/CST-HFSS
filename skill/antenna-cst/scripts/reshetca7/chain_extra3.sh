cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
for s in c7 c7+13 c7+13+23 c7+6+26 c7+6+26+13 c7+10+30; do python sub_perangle3.py pp_hex37_d7p2_G $s 24 20,15,10 > logs/extra3_$s.txt 2>&1 & done; wait
echo "ДОП3 ГОТОВО" > logs/extra3_done.txt
