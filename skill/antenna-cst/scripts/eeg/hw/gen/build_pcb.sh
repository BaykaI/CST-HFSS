#!/bin/bash
# Плата: генерация -> нормы проекта -> DRC с заливкой зон (с сохранением) -> сводка
set -e
cd "$(dirname "$0")/.."
KP="/c/Program Files/KiCad/10.0/bin/python.exe"; KC="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
"$KP" -I gen/make_pcb.py 2>&1 | grep -v "^$" | grep -E "входных|трассировка|FAIL|скошено|сшивающих|Error|Trace|line " || true
"$KP" -I gen/silk_place.py | grep -v "^$" || true
python -I gen/fix_pro.py eeg_ads1299.kicad_pro >/dev/null
"$KC" pcb drc --refill-zones --save-board --schematic-parity --format json -o drc.json eeg_ads1299.kicad_pcb >/dev/null 2>&1 || true
# обрывки заливки на узких перемычках -> запреты -> перезаливка
"$KP" -I gen/fix_slivers.py | grep -v "^$" || true
"$KC" pcb drc --refill-zones --save-board --schematic-parity --format json -o drc.json eeg_ads1299.kicad_pcb >/dev/null 2>&1 || true
python -I gen/drc_report.py
