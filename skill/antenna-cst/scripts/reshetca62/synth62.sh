#!/bin/bash
# после поэлементных расчётов: синтез на излучателях ⌀6,2 (законы, Парето, пьедестал, широкий луч), не более 3 процессов python
cd /c/WORK/reshetca62
until grep -q "ВСЁ ГОТОВО" logs/pp62_progress.txt 2>/dev/null; do sleep 120; done
export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
L=logs/synth62.txt
echo "$(date +%H:%M) старт синтеза" > $L
python -W ignore extract_article2.py >> $L 2>&1; echo "$(date +%H:%M) extract rc=$?" >> $L
ex() { python -W ignore explore.py $1 $2 $3 $4 > logs/explore_$4.txt 2>&1; echo "$(date +%H:%M) explore $4 rc=$?" >> $L; }
ex pp_g25_d8_S g25_d8_S 8 C3 & ex pp_g36_d8_S g36_d8_S 8 C5 & ex pp_p20_d8_S p20_d8_S 8 C1 & wait
ex pp_g25_d6p5_S g25_d6p5_S 6.5 B3 & ex pp_g32_d6p5_S g32_d6p5_S 6.5 B4 & wait
pa() { python -W ignore pareto_laws.py $1 $2 5 > logs/pareto_$2.txt 2>&1; echo "$(date +%H:%M) pareto $2 rc=$?" >> $L; }
pa pp_g25_d8_S C3 & pa pp_g36_d8_S C5 & pa pp_p20_d8_S C1 & wait
pa pp_g25_d6p5_S B3 & pa pp_g32_d6p5_S B4 &
python -W ignore pedestal_sweep.py > logs/pedestal62.txt 2>&1; echo "$(date +%H:%M) pedestal rc=$?" >> $L
wait
python -W ignore post62_extra.py >> $L 2>&1; echo "$(date +%H:%M) extra rc=$?" >> $L
python -W ignore collect_verify.py >> $L 2>&1; echo "$(date +%H:%M) collect rc=$?" >> $L
python -W ignore theory_checks2.py >> $L 2>&1; echo "$(date +%H:%M) th2 rc=$?" >> $L
python -W ignore wide_quad.py >> $L 2>&1; echo "$(date +%H:%M) quad rc=$?" >> $L
python -W ignore wide_quad3.py >> $L 2>&1; echo "$(date +%H:%M) quad3 rc=$?" >> $L
python -W ignore wide_report.py >> $L 2>&1; echo "$(date +%H:%M) wrep rc=$?" >> $L
python -W ignore wide_report3.py >> $L 2>&1; echo "$(date +%H:%M) wrep3 rc=$?" >> $L
echo "$(date +%H:%M) СИНТЕЗ ГОТОВ" >> $L
