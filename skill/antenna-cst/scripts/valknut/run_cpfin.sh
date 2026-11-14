cd /c/WORK/valknut
P=$(python -c "import json;print(json.dumps(json.load(open('cp_fin_params.json'))['params']))")
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" mant.py cp_final "$P" "2.35,2.4,2.45,2.5,2.55,2.6" fdfine > logs_cp_final.txt 2>&1
PYTHONIOENCODING=utf-8 python ffsum.py cp_final >> logs_cp_final.txt 2>&1
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" -c "
import json,batch;batch.B1=(2.35,2.60);batch.B2=(2.40,2.50);o=json.load(open('runs/cp_final/res.json'));print(batch.line('cp_final',{},[],batch.metrics(o),0)+' | ЭЛЛ '+' '.join('%.2f:%s%.2f'%q for q in batch.ellip(o)))" >> logs_cp_final.txt 2>&1
echo '[{"tag":"cp_eps44","eps":4.4,"ff":[2.4,2.45,2.5]},{"tag":"cp_eps46","eps":4.6,"ff":[2.4,2.45,2.5]}]' > cptol.json
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" batch.py cptol.json cp_fin_params.json > logs_batch_cptol.txt 2>&1
echo "КП ГОТОВО" >> logs_cp_final.txt
