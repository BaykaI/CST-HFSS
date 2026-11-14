cd /c/WORK/valknut
until grep -q "ПАКЕТ ГОТОВ cp2" logs_batch.txt; do sleep 10; done
sleep 15
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" batch.py cp3.json fin_params.json > logs_batch_cp3.txt 2>&1
