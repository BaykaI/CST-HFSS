cd /c/WORK/valknut
until grep -q "ПАКЕТ ГОТОВ cp1" logs_batch.txt; do sleep 10; done
sleep 15
PYTHONIOENCODING=utf-8 "/c/Program Files/CST Studio Suite 2026/Python/python.exe" batch.py cp2.json fin_params.json > logs_batch_cp2.txt 2>&1
