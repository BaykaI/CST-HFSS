#!/bin/bash
# расширение луча 6×6 без углов при шаге 6,8 мм: прежние серии + новые фазовые методы (после синтеза законов)
cd /c/WORK/reshetca62
export OMP_NUM_THREADS=2 PYTHONIOENCODING=utf-8
until grep -q "СИНТЕЗ 6,8 ГОТОВ" logs/chain68_synth.txt 2>/dev/null; do sleep 30; done
P=pp_g32_d6p8_S
python -W ignore wide_beam2.py $P B4 amp 0 > logs/w2_B4_amp.txt 2>&1 &
python -W ignore wide_beam2.py $P B4 phase 0 > logs/w2_B4_phase.txt 2>&1 &
python -W ignore wide_beam2.py $P B4 both 0 > logs/w2_B4_both.txt 2>&1 &
python -W ignore wide_beam3.py $P B4 phase 0 120 7 14 h > logs/w3_B4_phase.txt 2>&1 &
python -W ignore wide_beam3.py $P B4 both 0 120 7 14 h > logs/w3_B4_both.txt 2>&1 &
python -W ignore wide_phase_new.py B4 anal > logs/wphase_B4_anal.txt 2>&1 &
wait
python -W ignore wide_phase_new.py B4 free 300 1 > logs/wphase_B4.txt 2>&1 &
python -W ignore wide_phase_new.py B4 freer 150 3 > logs/wphaser_B4.txt 2>&1 &
for f in итог/wide3_B4_phase_0_s7_h.json итог/wide3_B4_both_0_s7_h.json; do python -W ignore wide_polish2.py $f > logs/wpol_$(basename $f .json).txt 2>&1 & done
wait
python -W ignore wide_quad3.py > logs/wide_quad3.txt 2>&1
echo "ШИРОКИЙ 6,8 ГОТОВ"
