cd /c/WORK/valknut
P=$(python -c "import json;d=json.load(open('fin_params.json'))['params'];d['mirror']=1.0;print(json.dumps(d))")
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" mant.py mir1 "$P" "2.35,2.45,2.6,2.8" fd > logs_mir1.txt 2>&1
PYTHONIOENCODING=utf-8 python ffsum.py mir1 >> logs_mir1.txt 2>&1
echo ГОТОВО >> logs_mir1.txt
