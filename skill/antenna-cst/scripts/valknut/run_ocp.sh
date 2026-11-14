cd /c/WORK/valknut
until grep -q "ПАКЕТ ГОТОВ cp3" logs_batch.txt; do sleep 10; done
sleep 15
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" opt2.py 30 '{"names":["p","fs","fsy","Lp","Wp"],"x0":[17.38,0.80,1.03,22.05,15.5],"step":[0.5,0.03,0.02,0.6,0.8],"base":"cp_base.json","B1":[2.35,2.60],"B2":[2.40,2.50],"ff":[2.40,2.45,2.50],"sense":"R","ell_goal":0.75,"ell_w":3.0,"pfx":"k"}' > logs_k_run.txt 2>&1
