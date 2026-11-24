#!/bin/bash
# Ночная цепочка 23.11: оптимизация без цепи, цель - нормаль (жёстко K <= 1,5) и 55° в плоскости 90°.
# 1) шаг 12,3 мм (продолжение o9, посчитанные точки берутся из кэша); 2) шаг 11,5 мм (o11).
cd /c/WORK/starlink_mini/cst
export PYTHONIOENCODING=utf-8
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
OPTS='maxfev=70 sc=1 net=0 scan=55 sphi=90 starg=2.0 wk0=3 k0lim=1.5 wmin=1 mesh=fdo'
VARS='vars=t_d,eps_d,Ls,xo,lstA,D1,D2,t_a,wf'
echo "$(date +%H:%M:%S) цепочка: старт o9 (шаг 12,3)" >> chain_night.log
"$PY" opt_cell.py o9 results/start_o9.json $VARS $OPTS 'fix={"fmin":10.5,"fmax":14.7}' >> o9.out 2>&1
echo "$(date +%H:%M:%S) цепочка: o9 закончен (код $?), старт o11 (шаг 11,5)" >> chain_night.log
"$PY" opt_cell.py o11 results/start_o11.json $VARS $OPTS 'fix={"fmin":10.5,"fmax":14.7}' >> o11.out 2>&1
echo "$(date +%H:%M:%S) цепочка: o11 закончен (код $?)" >> chain_night.log
