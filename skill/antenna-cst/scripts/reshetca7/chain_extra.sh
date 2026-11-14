cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2
for s in c7+13 c7+23 c7+13+23 c7+6+26 c7+10+30 c7+6+26+13; do python sub_perangle3.py pp_hex37_d7p2_G $s 20 20 > logs/extra_$s.txt 2>&1 & done; wait
echo "ДОП ГОТОВО" > logs/extra_done.txt
