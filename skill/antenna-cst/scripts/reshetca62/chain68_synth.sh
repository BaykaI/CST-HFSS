#!/bin/bash
# синтез по покомпонентным расчётам для шага 6,8 мм (законы, Парето, простые законы, пьедестал)
cd /c/WORK/reshetca62
export OMP_NUM_THREADS=2 PYTHONIOENCODING=utf-8
python -W ignore explore.py pp_g25_d6p8_S g25_d6p8_S 6.8 B3 > logs/explore_B3.txt 2>&1 &
python -W ignore explore.py pp_g32_d6p8_S g32_d6p8_S 6.8 B4 > logs/explore_B4.txt 2>&1 &
python -W ignore pareto_laws.py pp_g25_d6p8_S B3 > logs/pareto_B3.txt 2>&1 &
python -W ignore pareto_laws.py pp_g32_d6p8_S B4 > logs/pareto_B4.txt 2>&1 &
wait
python -W ignore post62_extra.py simple > logs/post62_simple.txt 2>&1
python -W ignore pedestal_sweep.py > logs/pedestal_sweep.txt 2>&1
echo "СИНТЕЗ 6,8 ГОТОВ"
