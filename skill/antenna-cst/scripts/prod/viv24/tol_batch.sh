#!/bin/bash
# допуски и сходимость: каждый вариант - своя копия проекта, затем выгрузка 1D
PY="/c/Program Files/CST Studio Suite 2026/Python/python.exe"
export PYTHONIOENCODING=utf-8
cd /c/WORK/prod/viv24
for spec in "fine adapt=fine" "h143 h_diel=1.43" "e42 eps=4.2" "e46 eps=4.6"; do
  set -- $spec
  tag=$1; shift
  "$PY" -u run_cst.py tol_$tag "$@" > run_tol_$tag.log 2>&1
  "$PY" -u extract.py tol_$tag noff=1 >> run_tol_$tag.log 2>&1
  echo "done $tag" >> tol_batch.log
done
