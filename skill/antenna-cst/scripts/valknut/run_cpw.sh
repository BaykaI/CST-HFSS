cd /c/WORK/valknut
P=$(python -c "import json;print(json.dumps(json.load(open('cpw_fin_params.json'))['params']))")
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" mant.py cpw_final "$P" "2.35,2.38,2.41,2.44,2.47,2.5,2.55" fdfine > logs_cpw_final.txt 2>&1
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" -c "
import json,batch;batch.B1=(2.35,2.55);batch.B2=(2.38,2.50);o=json.load(open('runs/cpw_final/res.json'));print(batch.line('cpw_final',{},[],batch.metrics(o),0)+' | ЭЛЛ '+' '.join('%.2f:%s%.2f'%q for q in batch.ellip(o))+' | конус '+' '.join('%.2f'%q for q in batch.ellip_cone(o,30)))" >> logs_cpw_final.txt 2>&1
echo '[{"tag":"cpw_eps44","eps":4.4,"ff":[2.38,2.44,2.5]},{"tag":"cpw_eps46","eps":4.6,"ff":[2.38,2.44,2.5]},{"tag":"cpw_ag05","ag":0.05,"ff":[2.38,2.44,2.5]},{"tag":"cpw_rr2","rr":2.0,"ff":[2.38,2.44,2.5]}]' > cpwtol.json
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" batch.py cpwtol.json cpw_fin_params.json > logs_batch_cpwtol.txt 2>&1
echo "КПW ГОТОВО" >> logs_cpw_final.txt
