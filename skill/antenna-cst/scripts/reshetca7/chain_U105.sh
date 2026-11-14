cd /c/WORK/reshetca7
export PYTHONIOENCODING=utf-8
bash run_pp.sh queue_hexU2.txt > logs/hexU2_pp.txt 2>&1
for pp in pp_hex37_d7p2_U10 pp_hex37_d7p2_U5; do
  python pol_check.py $pp > logs/${pp}_an.txt 2>&1
  python scan_study.py $pp >> logs/${pp}_an.txt 2>&1
  for s in c7 c7+13 c7+6+26+13; do python sub_perangle4.py $pp $s 24 20 >> logs/${pp}_an.txt 2>&1; done
done
echo "U2 ГОТОВО" >> logs/hexU2_pp.txt
