cd /c/WORK/valknut
P=$(python -c "import json;print(json.dumps(json.load(open('fin_params.json'))['params']))")
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" mant.py vk_final "$P" "2.3,2.4,2.45,2.5,2.6,2.7,2.8,2.9" fdwide > logs_vk_final.txt 2>&1
PYTHONIOENCODING=utf-8 python ffsum.py vk_final >> logs_vk_final.txt 2>&1
echo '[{"tag":"vk_eps44","eps":4.4},{"tag":"vk_eps46","eps":4.6}]' > tol2.json
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" batch.py tol2.json fin_params.json > logs_batch_run4.txt 2>&1
echo "ФИНАЛ ГОТОВ" >> logs_vk_final.txt
