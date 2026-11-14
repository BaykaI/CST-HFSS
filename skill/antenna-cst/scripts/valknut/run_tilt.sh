cd /c/WORK/valknut
until grep -q "ПАКЕТ ГОТОВ tol1" logs_batch.txt; do sleep 10; done
sleep 15
for v in "tl_0 0" "tl_15 1.5" "tl_30 3.0"; do
  set -- $v
  P=$(python -c "import json;d=json.load(open('nom_params.json'))['params'];d['msy']=$2;print(json.dumps(d))")
  PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" mant.py $1 "$P" "2.35,2.45,2.6,2.8" fd > logs_$1.txt 2>&1
  PYTHONIOENCODING=utf-8 python ffsum.py $1 >> logs_tilt.txt 2>&1
done
echo "НАКЛОН ГОТОВ" >> logs_tilt.txt
