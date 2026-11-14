cd /c/WORK/valknut
P=$(python -c "import json;print(json.dumps(json.load(open('runs/e_wp15_p19/res.json'))['params']))")
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" mant.py ffq0 "$P" "2.3,2.45,2.6,2.8" fd > logs_ffq0.txt 2>&1
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" opt2.py 30 '{"names":["Lp","Wp","yf","p","fs"],"x0":[21.79,15.0,-9.06,19.0,0.93],"step":[1.0,2.0,1.0,0.8,0.04],"base":"runs/e_wp15_p19/res.json","B1":[2.25,2.85],"B2":[2.35,2.60],"pfx":"q"}' > logs_q_run.txt 2>&1
