cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
for s in c7+10+30 c7+23; do python sub_perangle3.py pp_hex37_d7p2_U $s 24 20,15,10 > logs/U24_$s.txt 2>&1; done
for s in c7 c7+13 c7+6+26+13 c7+13+23; do python sub_perangle3.py pp_hex37_d7p2_U $s 20 20,15,10,5 > logs/U20_$s.txt 2>&1; done
python sub_perangle3.py pp_hex37_d7p2_U c7 24 5 >> logs/U24_c7.txt 2>&1
echo done > logs/U2_done.txt
