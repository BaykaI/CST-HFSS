cd /c/WORK/valknut
until grep -q "ПАКЕТ ГОТОВ cpwtol.json" logs_batch.txt; do sleep 10; done
sleep 15
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" batch.py cpwtol2.json cpw_fin_params.json > logs_batch_cpwtol2.txt 2>&1
