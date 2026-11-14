cd /c/WORK/reshetca7
run(){ for s in "$@"; do PYTHONIOENCODING=utf-8 python sub_onoff.py pp_hex37_d7p2_G $s 20 >> logs/onoff.txt 2>&1; done; }
run c4 c9x c13 & run c7 c9y & run c19 & wait
echo "ВКЛВЫКЛ ГОТОВО" >> logs/onoff.txt
