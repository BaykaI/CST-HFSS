cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
run() { for s in "$@"; do python sub_perangle4.py $PP $s 24 $ANG >> logs/P4_${PP##*_}_$s.txt 2>&1; done; }
for ANG in 20 15,10; do
 for PP in pp_hex37_d7p2_U pp_hex37_d7p2_G; do
  run c7 c7+13 &
  run c7+23 c7+13+23 &
  run c7+6+26+13 c7+6+26 c7+10+30 &
  wait
 done
done
echo done > logs/P4_done.txt
